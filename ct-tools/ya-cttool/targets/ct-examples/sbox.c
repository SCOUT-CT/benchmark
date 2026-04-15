#include <stdint.h>

#include "ctexamples.h"

#define DATA_LEN 16

uint8_t data[DATA_LEN];

int main(int argc, char** argv) {

    if (argc < 3)
		return 0;
	
	char secret = argv[1][0];

	for (int i = 0; i < DATA_LEN; i++) {
		data[i] = secret;
	}
	
	sbox_substitute((state_t *) data);
	
	return 0;
}