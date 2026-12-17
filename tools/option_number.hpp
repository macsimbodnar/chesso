// A tool's numeric option, read whole or refused by name. S365.
//
// `atoi` and `atof` read the longest prefix that looks like a number and answer
// 0 when there is none, so `tuner --lambda O.5` fitted at lambda 0 and
// `--epochs 200x` ran 200 epochs, each exiting 0 as the run that was asked for
// (2026-12-01_tools_methods-F09). Here a value is taken only when the whole
// text is the number and the number is in the option's range; anything else is
// one line on stderr naming the option and the text, and false. The caller
// exits 1. Written for tools/tuner.cpp and kept apart so S395's three tools,
// datagen, feature_audit and margin_census, take the same check rather than a
// second one.
#pragma once

#include <cctype>
#include <cerrno>
#include <cinttypes>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>

namespace option_number
{

// A whole number in [low, high], stored as T; the caller keeps high within T.
// The first character has to be a digit or a plus: strtoull skips leading
// spaces and reads "-1" as 2^64 - 1.
template <typename T>
bool whole(const char* option,
           const char* text,
           uint64_t low,
           uint64_t high,
           T* out)
{
  const bool digit_first =
      std::isdigit(static_cast<unsigned char>(text[0])) || text[0] == '+';
  char* end = nullptr;
  errno = 0;
  const unsigned long long value = std::strtoull(text, &end, 10);

  if (!digit_first || *end != '\0' || errno == ERANGE || value < low ||
      value > high) {
    fprintf(stderr,
            "%s: cannot read '%s' as a whole number in [%" PRIu64 ", %" PRIu64
            "]\n",
            option, text, low, high);
    return false;
  }

  *out = static_cast<T>(value);
  return true;
}


// whole() for the one range below 0 an option has: datagen's --opening-limit,
// where -1 discards every opening (tests/test_datagen_exit.sh). S395. The
// first character after a sign has to be a digit, since strtoll skips spaces.
template <typename T>
bool integer(const char* option,
             const char* text,
             int64_t low,
             int64_t high,
             T* out)
{
  const char* digits = (text[0] == '-' || text[0] == '+') ? text + 1 : text;
  const bool digit_first = std::isdigit(static_cast<unsigned char>(digits[0]));
  char* end = nullptr;
  errno = 0;
  const long long value = std::strtoll(text, &end, 10);

  if (!digit_first || *end != '\0' || errno == ERANGE || value < low ||
      value > high) {
    fprintf(stderr,
            "%s: cannot read '%s' as a whole number in [%" PRId64 ", %" PRId64
            "]\n",
            option, text, low, high);
    return false;
  }

  *out = static_cast<T>(value);
  return true;
}


// A finite number in [low, high]; `range` is that interval as the message
// prints it, since a half-open one is passed as the nearest double inside it.
// The first character may not be a space, as above. "nan" and "inf" are read
// whole by strtod and refused here, as is an overflow, which reads as inf; an
// underflow reads as 0 or a subnormal and is taken as that.
inline bool real(const char* option,
                 const char* text,
                 double low,
                 double high,
                 const char* range,
                 double* out)
{
  const bool starts =
      text[0] != '\0' && !std::isspace(static_cast<unsigned char>(text[0]));
  char* end = nullptr;
  const double value = std::strtod(text, &end);

  if (!starts || *end != '\0' || !std::isfinite(value) || value < low ||
      value > high) {
    fprintf(stderr, "%s: cannot read '%s' as a finite number in %s\n", option,
            text, range);
    return false;
  }

  *out = value;
  return true;
}

}  // namespace option_number
