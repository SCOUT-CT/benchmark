#include <stdint.h>
#include <stdlib.h>

#include <hydrogen.h>

uint8_t sk[hydro_sign_SECRETKEYBYTES] = {};
uint8_t seed[hydro_sign_SEEDBYTES] = {};

int main(int argc, char **argv)
{

    hydro_sign_keypair kp = {pk : {}, sk : sk};
    hydro_sign_keygen_deterministic(&kp, seed);

    exit(0);
}
