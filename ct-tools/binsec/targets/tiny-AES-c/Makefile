CC = gcc
LD = gcc
CFLAGS = -g -fno-inline -fno-split-stack -static

LIB_NAME = tinyaes
ifeq ($(strip $(LIB_PATH_BASE)),)
$(error Environment variable LIB_PATH_BASE is empty or not defined)
endif
LIB_PATH = $(LIB_PATH_BASE)/tiny-AES-c
INCLUDE = -I$(LIB_PATH)
LIB_EXT = .a
BUILD_DIR = ../../build
_libPath = $$(realpath $(LIB_PATH))
_buildDir = $(BUILD_DIR)/
_libArgs = -L$(_libPath) -l:aes$(LIB_EXT)

BIN_SRC_MAP = \
	$(LIB_NAME)-aes_encrypt:aes_encrypt.c


BINARIES := $(foreach pair,$(BIN_SRC_MAP),$(firstword $(subst :, ,$(pair))))

TARGETS := $(addprefix $(_buildDir),$(BINARIES))

$(_buildDir)%:
	@name=$*; \
	outputFile=$$(realpath $@); \
	src=$$(echo $(BIN_SRC_MAP) | tr ' ' '\n' | grep "^$$name:" | cut -d: -f2); \
	echo "Compiling $$name from $$src..."; \
	$(CC) $(CFLAGS) $$src $(INCLUDE) $(_libArgs) -o $$outputFile;

all: $(TARGETS)

clean:
	rm -f $(addprefix $(_buildDir),$(BINARIES))

.PHONY: clean, clean-lib