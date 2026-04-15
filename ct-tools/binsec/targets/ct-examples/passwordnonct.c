#include <stdint.h>
#include <stdlib.h>
#include "ctexamples.h"

#define LEN 16

char psswd[LEN];
char candidate[LEN];

int main(int argc, char **argv)
{

    int res = check_password_nonct(candidate, psswd, LEN);

    res |= res >> 1;
    res |= res >> 2;
    res |= res >> 4;
    res |= res >> 8;
    res |= res >> 16;
    res = (res & 1) | (res >> 31);

    exit(res);
}