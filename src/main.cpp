#include <iostream>
#include <string>
#include "log.hpp"
#include "uci.hpp"


// A line ends at '\n' or at '\r', so "\r\n" and "\n\r" read as a line and an
// empty one. Each byte is taken as it arrives: a line ending in '\r' is handed
// over at once, never after the byte that follows it.
static bool read_line(std::string* line)
{
  line->clear();

  char c;

  while (std::cin.get(c)) {
    if (c == '\n' || c == '\r') { return true; }

    line->push_back(c);
  }

  // The input ended: a last line with no line end is still a line.
  return !line->empty();
}


int main(int argc, char** argv)
{
  uci_init();

  // OpenBench runs a public engine as `./binary bench`: it must print a final
  // node count and a nodes-per-second count and then exit. The command itself
  // is the same one the UCI loop dispatches, so the stdin form
  // `printf 'bench\nquit\n' | chesso` prints the identical signature. S189.
  if (argc > 1 && std::string(argv[1]) == "bench") {
    std::string line = "bench";

    for (int i = 2; i < argc; i++) {
      line += " ";
      line += argv[i];
    }

    uci_process_line(line);
    uci_shutdown();

    return 0;
  }

  while (uci_is_running()) {
    std::string input;

    // At the end of the input read_line() keeps failing. Without this the
    // loop would spin forever on a closed pipe.
    if (!read_line(&input)) {
      LOG_I << "stdin closed" << END_I;
      break;
    }

    uci_process_line(input);
  }

  uci_shutdown();

  return 0;
}
