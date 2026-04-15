#include <stdint.h>
#include <stdio.h>

#include "aes.h"

#define KEY_LEN 16
#define AES_BLOCK_LEN 16
#define DATA_LEN AES_BLOCK_LEN

uint8_t key[KEY_LEN] = {};
uint8_t data[AES_BLOCK_LEN] = {};

int run(FILE *input)
{

    uint8_t data[DATA_LEN] = {};
    uint8_t key[KEY_LEN];

    if (fread(key, 1, KEY_LEN, input) != KEY_LEN)
        return 1;

    struct AES_ctx ctx;
    AES_init_ctx(&ctx, key);
    AES_ECB_encrypt(&ctx, data);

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