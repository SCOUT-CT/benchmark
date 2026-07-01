#include <stdint.h>
#include <stdlib.h>

#include <aes.h>

#define KEY_LEN 16
#define AES_BLOCK_LEN 16

uint8_t key[KEY_LEN] = {};
uint8_t data[AES_BLOCK_LEN] = {};

int main(int argc, char* argv[]) {

    struct AES_ctx ctx;

    AES_init_ctx(&ctx, key);

    AES_ECB_encrypt(&ctx, data);

    exit(0);

}
