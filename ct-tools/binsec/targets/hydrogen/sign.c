#include <stdint.h>
#include <stdlib.h>
#include "hydrogen.h"

#define CTX_LEN 8

uint8_t signature[hydro_sign_BYTES];
uint8_t sk[hydro_sign_SECRETKEYBYTES];
char ctx[CTX_LEN];

int main(int argc, char** argv) {
    
    hydro_sign_state st;

    /* Sign the message using the secret key */
    hydro_sign_init(&st, ctx);
    int res = hydro_sign_final_create(&st, signature, sk);
    
    res |= res >> 1;
    res |= res >> 2;
    res |= res >> 4;
    res |= res >> 8;
    res |= res >> 16;
    res = (res & 1) | (res >> 31);

    exit(res);
}