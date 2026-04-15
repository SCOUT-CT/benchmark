#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <sys/random.h>

#include "bearssl.h"

#define KEY_LEN 16
#define AES_BLOCK_LEN 16
#define AES_NB_BLOCK 2
#define DATA_LEN AES_BLOCK_LEN *AES_NB_BLOCK

static void generate_iv(uint8_t iv[AES_BLOCK_LEN])
{
    ssize_t n = getrandom(iv, AES_BLOCK_LEN, 0);
    if (n != AES_BLOCK_LEN)
    {
        printf("Error while generating an IV.");
        abort();
    }
}


int run(FILE *input)
{

    uint8_t key[KEY_LEN] = {};
    uint8_t data[DATA_LEN] = {};
    uint8_t iv[AES_BLOCK_LEN];

    generate_iv(iv);
    if (fread(key, 1, KEY_LEN, input) != KEY_LEN)
        return 1;

    br_aes_small_cbcdec_keys ctx;
    br_aes_small_cbcdec_init(&ctx, key, KEY_LEN);
    br_aes_small_cbcdec_run(&ctx, (void *)data, iv, DATA_LEN);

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