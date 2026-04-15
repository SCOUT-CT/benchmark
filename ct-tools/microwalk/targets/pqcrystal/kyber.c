#include "kem.h"
#include "randombytes.h"
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define NTESTS 1000

uint8_t pk[CRYPTO_PUBLICKEYBYTES];
uint8_t sk[CRYPTO_SECRETKEYBYTES];
uint8_t ct[CRYPTO_CIPHERTEXTBYTES];
uint8_t key_a[CRYPTO_BYTES];
uint8_t key_b[CRYPTO_BYTES];

// static int test_keys(void) {

//   // Alice generates a public key
//   crypto_kem_keypair(pk, sk);

//   // Bob derives a secret key and creates a response
//   crypto_kem_enc(ct, key_b, pk);

//   // Alice uses Bobs response to get her shared key
//   crypto_kem_dec(key_a, ct, sk);

//   if (memcmp(key_a, key_b, CRYPTO_BYTES)) {
//     printf("ERROR keys\n");
//     return 1;
//   }

//   return 0;
// }

uint8_t pk[CRYPTO_PUBLICKEYBYTES];
uint8_t sk[CRYPTO_SECRETKEYBYTES];
uint8_t ct[CRYPTO_CIPHERTEXTBYTES];
uint8_t key_a[CRYPTO_BYTES];
uint8_t key_b[CRYPTO_BYTES];

extern void RunTarget(FILE *input) { crypto_kem_dec(key_a, ct, sk); }

extern void InitTarget(FILE *input) {
  // Alice generates a public key
  crypto_kem_keypair(pk, sk);

  // Bob derives a secret key and creates a response
  crypto_kem_enc(ct, key_b, pk);
}
