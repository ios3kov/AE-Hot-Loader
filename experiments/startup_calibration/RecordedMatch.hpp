#pragma once
#ifdef AEHL_TERMINAL_READER
#include "TerminalReaderGate.hpp"
#endif

namespace startup_match {
// Typed captured value only; no table reload inside the visible call edge.
template<class Function, class Key>
__attribute__((noinline, disable_tail_calls))
auto Invoke(Function function, Key key, char* output) -> decltype(function(key, output)) {
#ifdef AEHL_TERMINAL_READER
    return startup_terminal::Invoke(function,key,output);
#else
    return function(key, output);
#endif
}

template<class Function, class Key, class Begin, class End>
auto Once(Function slot, Key key, char* output, Begin begin, End end)
    -> decltype(slot(key, output)) {
    const auto captured = slot;
    begin(captured); // Refusal here means no invocation.
    const auto status = Invoke(captured, key, output);
    end(status); // A failed end leaves the begin incomplete.
    return status;
}
} // namespace startup_match
