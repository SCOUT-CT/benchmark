#include <stdint.h>
#include <stdlib.h>

#include "ctexamples.h"

#define DATA_LEN 16

uint8_t buff[16] = {};

int main(void) {

	sbox_substitute((state_t*) buff);

	exit(0);
}
