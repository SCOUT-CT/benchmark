#include "kem.h"
#include "indcpa.h"
#include <stddef.h>
#include <stdint.h>

uint8_t sk[KYBER_INDCPA_SECRETKEYBYTES];
uint8_t ct[KYBER_INDCPA_BYTES];
uint8_t message[KYBER_INDCPA_MSGBYTES];

int main(int argc, char *argv[]) {

  if (argc < 3)
    return 0;

  char secret = argv[1][0];
  char public = argv[2][0];

  for (int i = 0; i < KYBER_INDCPA_SECRETKEYBYTES; i++) {
    sk[i] = (uint8_t)secret;
  }

  for (int i = 0; i < KYBER_INDCPA_MSGBYTES; i++) {
    message[i] = 0;
  }

  for (int i = 0; i < KYBER_INDCPA_BYTES; i++) {
    ct[i] = (uint8_t)public;
  }


  // Alice generates a public key
  // crypto_kem_keypair(pk, sk);

  // Bob derives a secret key and creates a response
  //crypto_kem_enc(ct, key_b, pk);

  // // Alice uses Bobs response to get her shared key
  // crypto_kem_dec(key_a, ct, sk);
  indcpa_dec(message, ct, sk);

  return 0;
}
