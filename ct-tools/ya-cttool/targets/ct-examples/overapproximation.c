#include <stdio.h>
#include "ctexamples.h"

int main(int argc, char** argv){
	if (argc < 3)
		return 0;

	char secret = argv[1][0];
	char public = argv[2][0];
	
	overapproximation(secret, public);
	
	return 0;

}
