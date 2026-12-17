#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <sys/mman.h>
#include <algorithm>
#include <cerrno>
#include <cstddef>
#include <cstdint>
#include <string>
#include <utility>
#include <vector>
#include "data_structures.hpp"
#include "test_helpers.hpp"
#include "uci.hpp"

// S393. A `setoption name Hash` the machine cannot allocate in full is
// answered on stdout: the size asked and the size granted, or that the engine
// plays without a table. Until S393 only the log knew, and the log is
// `if (false)` under NDEBUG.
//
// The failure is made at link time, not in the engine. tests/CMakeLists.txt
// links this binary with `--wrap=mmap` and `--wrap=calloc`, which sends the
// engine's own calls to the two functions below; each refuses a request larger
// than `refuse_above` the way the real one refuses memory it cannot give --
// MAP_FAILED or nullptr, errno ENOMEM -- and passes every other request to the
// real function. So the engine's tt_allocate() and tt_resize() run unchanged,
// and nothing of the test is in the shipped binary. An address-space limit
// (`ulimit -v`) around the real binary was the other way; the step file says
// why it was not taken. GNU ld and lld have `--wrap`, Apple's linker does not,
// so on macOS this binary is not built and its ctest entry says so and is
// listed as skipped.

extern "C"
{
  void* __real_mmap(void* address,
                    size_t length,
                    int protection,
                    int flags,
                    int fd,
                    off_t offset);
  void* __real_calloc(size_t count, size_t size);
}

static size_t refuse_above = SIZE_MAX;
static int refused = 0;
static size_t largest_passed = 0;

extern "C" void* __wrap_mmap(void* address,
                             size_t length,
                             int protection,
                             int flags,
                             int fd,
                             off_t offset)
{
  if (length > refuse_above) {
    refused++;
    errno = ENOMEM;
    return MAP_FAILED;
  }

  largest_passed = std::max(largest_passed, length);

  return __real_mmap(address, length, protection, flags, fd, offset);
}

extern "C" void* __wrap_calloc(size_t count, size_t size)
{
  size_t bytes = 0;

  if (!__builtin_mul_overflow(count, size, &bytes) && bytes > refuse_above) {
    refused++;
    errno = ENOMEM;
    return nullptr;
  }

  largest_passed = std::max(largest_passed, bytes);

  return __real_calloc(count, size);
}


static constexpr size_t MB = size_t(1024) * 1024;


// While one is alive the engine's mmap() and calloc() refuse every request
// over `bytes`; the counters start from zero with it.
struct refusing_above_t
{
  explicit refusing_above_t(size_t bytes)
  {
    refuse_above = bytes;
    refused = 0;
    largest_passed = 0;
  }

  ~refusing_above_t() { refuse_above = SIZE_MAX; }
};


static std::string joined(const std::vector<std::string>& lines)
{
  std::string text;

  for (const std::string& line : lines) {
    text += "[" + line + "] ";
  }

  return text;
}


// `lines` sent in order under a refusal above `bytes`, any search they start
// joined, then `isready`; returns everything printed. Joining first keeps a
// `go depth` from answering after `readyok`, and the capture from being read
// while a search thread still writes to it.
static std::vector<std::string> sent_refusing_above(
    size_t bytes,
    const std::vector<std::string>& lines)
{
  refusing_above_t refusing(bytes);
  stdout_capture_t capture;

  for (const std::string& line : lines) {
    uci_process_line(line);
  }

  uci_wait_for_search();
  uci_process_line("isready");

  return capture.lines();
}


// The output a refusal answers with: the line, then `readyok`. A function and
// not a braced list in the assertion, whose comma would split the macro's
// arguments.
static std::vector<std::string> line_then_readyok(const std::string& line)
{ return {line, "readyok"}; }


// Where `line` first is in `lines`, or lines.size() when it is not there.
static size_t index_of(const std::vector<std::string>& lines,
                       const std::string& line)
{
  return static_cast<size_t>(std::find(lines.begin(), lines.end(), line) -
                             lines.begin());
}


static size_t table_bytes()
{ return uci_tt()->cluster_count * sizeof(tt_cluster_t); }


TEST_SUITE("hash allocation")
{
  // 300 MB refused above: 4096 halves to 256 and 300 to 150. 2 MB refused
  // above: 3 halves to 1, in whole megabytes and not to 1.5, and the mapping of
  // 1 MB, which asks for 2 MB of slack, is refused, so calloc() grants it. The
  // precondition is the table itself, the size granted.
  TEST_CASE("a Hash granted in part names the size asked and the size granted")
  {
    uci_init();

    std::vector<std::string> lines =
        sent_refusing_above(300 * MB, {"setoption name Hash value 100000"});

    REQUIRE(refused > 0);
    REQUIRE_EQ(table_bytes(), 256 * MB);
    CHECK_MESSAGE(
        lines == line_then_readyok("info string refused [Hash] 100000, 4096 MB "
                                   "could not be allocated. Using 256 MB"),
        joined(lines));

    lines = sent_refusing_above(300 * MB, {"setoption name Hash value 300"});

    REQUIRE(refused > 0);
    REQUIRE_EQ(table_bytes(), 150 * MB);
    CHECK_MESSAGE(
        lines == line_then_readyok("info string refused [Hash] 300, 300 MB "
                                   "could not be allocated. Using 150 MB"),
        joined(lines));

    lines = sent_refusing_above(2 * MB, {"setoption name Hash value 3"});

    REQUIRE(refused > 0);
    REQUIRE_EQ(table_bytes(), 1 * MB);
    CHECK_MESSAGE(
        lines == line_then_readyok("info string refused [Hash] 3, 3 MB could "
                                   "not be allocated. Using 1 MB"),
        joined(lines));

    uci_shutdown();
  }


  // Every request refused: the engine keeps playing, with no table, and says
  // so. The `go` shows it plays; the last `setoption` that it recovers.
  TEST_CASE("a Hash no size of which is granted says the engine has no table")
  {
    uci_init();

    std::vector<std::string> lines =
        sent_refusing_above(0, {"setoption name Hash value 64"});

    REQUIRE(refused > 0);
    REQUIRE(uci_tt()->clusters == nullptr);
    CHECK_MESSAGE(
        lines == line_then_readyok(
                     "info string refused [Hash] 64, 64 MB could not be "
                     "allocated. Playing without a transposition table"),
        joined(lines));

    lines = sent_refusing_above(SIZE_MAX, {"position startpos", "go depth 3"});

    REQUIRE(uci_tt()->clusters == nullptr);
    REQUIRE_GE(lines.size(), 2u);
    CHECK_MESSAGE(lines[lines.size() - 2].rfind("bestmove ", 0) == 0,
                  joined(lines));
    CHECK_EQ(lines.back(), "readyok");

    lines = sent_refusing_above(SIZE_MAX, {"setoption name Hash value 16"});

    CHECK_EQ(table_bytes(), 16 * MB);
    CHECK_MESSAGE(lines == std::vector<std::string>{"readyok"}, joined(lines));

    uci_shutdown();
  }


  // The default at start-up and every size granted in full print nothing, so
  // a run that plays now plays as before. Each value is first shown allocated
  // through the wrapped calls, in full, with nothing refused.
  TEST_CASE("a Hash granted in full prints nothing new")
  {
    std::vector<std::string> lines;

    {
      stdout_capture_t capture;
      uci_init();
      lines = capture.lines();
    }

    REQUIRE_EQ(table_bytes(), size_t(TT_DEFAULT_MB) * MB);

    for (const std::string& line : lines) {
      CHECK_MESSAGE(line.find("[Hash]") == std::string::npos, line);
    }

    for (const std::pair<std::string, size_t>& test :
         std::vector<std::pair<std::string, size_t>>{
             {"64", 64}, {"16", 16}, {"1", 1}, {"-5", 1}, {"256", 256}}) {
      CAPTURE(test.first);

      lines = sent_refusing_above(300 * MB,
                                  {"setoption name Hash value " + test.first});

      REQUIRE_EQ(refused, 0);
      REQUIRE_GE(largest_passed, test.second * MB);
      REQUIRE_EQ(table_bytes(), test.second * MB);
      CHECK_MESSAGE(lines == std::vector<std::string>{"readyok"},
                    joined(lines));
    }

    // The other path to a full table: the mapping, 2 MB larger than the
    // table, is refused and calloc() grants the size in full.
    lines = sent_refusing_above(300 * MB, {"setoption name Hash value 299"});

    REQUIRE(refused > 0);
    REQUIRE_GE(largest_passed, 299 * MB);
    REQUIRE_EQ(table_bytes(), 299 * MB);
    CHECK_MESSAGE(lines == std::vector<std::string>{"readyok"}, joined(lines));

    uci_shutdown();
  }


  // A search running when the `setoption` arrives is stopped and joined
  // first, so the line comes right after its `bestmove` and right before
  // `readyok`, which ends the output.
  TEST_CASE(
      "the line comes after a running search's bestmove and before "
      "readyok")
  {
    uci_init();

    const std::vector<std::string> lines =
        sent_refusing_above(300 * MB, {"position startpos", "go infinite",
                                       "setoption name Hash value 100000"});
    const std::string expected =
        "info string refused [Hash] 100000, 4096 MB "
        "could not be allocated. Using 256 MB";

    REQUIRE_EQ(table_bytes(), 256 * MB);

    size_t bestmoves = 0;
    size_t bestmove_at = lines.size();

    for (size_t i = 0; i < lines.size(); ++i) {
      if (lines[i].rfind("bestmove ", 0) == 0) {
        bestmoves++;
        bestmove_at = i;
      }
    }

    REQUIRE_EQ(bestmoves, 1u);
    CHECK_MESSAGE(std::count(lines.begin(), lines.end(), expected) == 1,
                  joined(lines));
    CHECK_MESSAGE(index_of(lines, expected) == bestmove_at + 1, joined(lines));
    CHECK_MESSAGE(index_of(lines, expected) + 2 == lines.size(), joined(lines));
    CHECK_EQ(lines.back(), "readyok");

    uci_shutdown();
  }
}
