#include <stdint.h>
#include <stdlib.h>
#include "ctexamples.h"

uint32_t secret;
uint32_t public,n;

int main(int argc, char *argv[])
{

    uint64_t res = square_mult_nonct(public, secret, n);

    res |= res >> 1;
    res |= res >> 2;
    res |= res >> 4;
    res |= res >> 8;
    res |= res >> 16;
    res = (res & 1) | (res >> 31);

    exit(res);
}