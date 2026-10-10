#include <cstdio>
__attribute__((constructor)) static void init() { std::puts("IMAGE_INIT"); }
__attribute__((destructor)) static void done() { std::puts("IMAGE_FINI"); }
extern "C" __attribute__((visibility("default"))) int AEHL_LeaseAnchor = 73;
