#include <stdio.h>
#include <stdint.h>
#include "ctexamples.h"

#define DATA_LEN 1

extern void RunTarget(FILE *input)
{

	char secret[DATA_LEN];

	if (fread(secret, 1, DATA_LEN, input) != DATA_LEN)
		return;

	char x = 'x';
	char y = 'y';
	char z = 'z';

	overapproximation(secret[0], x);
	// overapproximation(secret[0], y);
	// overapproximation(secret[0], z);

	return;
}

extern void InitTarget(FILE *input)
{
}
