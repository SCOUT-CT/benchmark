#include <stdint.h>
#include <stdlib.h>

#include <bearssl.h>

#define KEY_LEN 16
#define AES_BLOCK_LEN 16
#define AES_NB_BLOCK 2
#define DATA_LEN AES_BLOCK_LEN * AES_NB_BLOCK
#define N_ROUND 2

uint8_t key[KEY_LEN] = {};
uint8_t data[DATA_LEN] = {};
uint8_t iv[AES_BLOCK_LEN] = {};

int main(int argc, char* argv[]) {

    br_aes_small_cbcdec_keys ctx;

    br_aes_small_cbcdec_init(&ctx, key, KEY_LEN);
    ctx.num_rounds = N_ROUND;

    br_aes_small_cbcdec_run(&ctx, (void*) data, iv, DATA_LEN);

    exit(0);

}
