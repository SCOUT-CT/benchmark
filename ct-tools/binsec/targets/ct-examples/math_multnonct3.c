#include <stdint.h>
#include <stdlib.h>
#include "ctexamples.h"

uint32_t secret;
uint32_t public;

int main(int argc, char *argv[])
{

    uint64_t res = binary_mult_nonct_3(public, secret);

    res |= res >> 1;
    res |= res >> 2;
    res |= res >> 4;
    res |= res >> 8;
    res |= res >> 16;
    res = (res & 1) | (res >> 31);

    exit(res);
}