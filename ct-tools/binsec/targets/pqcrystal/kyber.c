#include "kem.h"
#include "indcpa.h"
#include "randombytes.h"
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>

// uint8_t pk[CRYPTO_PUBLICKEYBYTES];
uint8_t sk[CRYPTO_SECRETKEYBYTES];
uint8_t ct[CRYPTO_CIPHERTEXTBYTES];
uint8_t message[KYBER_INDCPA_MSGBYTES];
uint8_t key_a[CRYPTO_BYTES];
// uint8_t key_b[CRYPTO_BYTES];

int main(int argc, char *argv[]) {

  // Alice generates a public key
  // crypto_kem_keypair(pk, sk);

  // Bob derives a secret key and creates a response
  //crypto_kem_enc(ct, key_b, pk);

  // // Alice uses Bobs response to get her shared key
  // int res = crypto_kem_dec(key_a, ct, sk);
  indcpa_dec(message, ct, sk);

  // res |= res >> 1;
  // res |= res >> 2;
  // res |= res >> 4;
  // res |= res >> 8;
  // res |= res >> 16;
  // res = (res & 1) | (res >> 31);

  // exit(res);
  //
  exit(0);

}
