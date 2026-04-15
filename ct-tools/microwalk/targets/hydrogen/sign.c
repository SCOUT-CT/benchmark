#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>

#include "hydrogen.h"

#define CTX_LEN 8


int run(FILE *input) {
    
    uint8_t sk[hydro_sign_SECRETKEYBYTES];
    uint8_t signature[hydro_sign_BYTES];
    char ctx[CTX_LEN] = "example";
    hydro_sign_state st;

    if (fread(sk, 1, hydro_sign_SECRETKEYBYTES, input) != hydro_sign_SECRETKEYBYTES)
        return 1;

    /* Sign the message using the secret key */
    hydro_sign_init(&st, ctx);
    int res = hydro_sign_final_create(&st, signature, sk);

    return 0;
}

extern void RunTarget(FILE *input)
{
    run(input);
}

extern void InitTarget(FILE *input)
{
    run(input);
}