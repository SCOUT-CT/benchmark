CC = gcc
LD = gcc
CFLAGS = -g -fno-inline -fno-split-stack 
LIB_NAME = BearSSL
ifeq ($(strip $(LIB_PATH_BASE)),)
$(error Environment variable LIB_PATH_BASE is empty or not defined)
endif
LIB_PATH = $(LIB_PATH_BASE)/$(LIB_NAME)
LIB_EXT = .a
BUILD_DIR = ../../build
INCLUDE = -I$(LIB_PATH)/inc

_libNameLower = $(shell echo $(LIB_NAME) | tr '[:upper:]' '[:lower:]')
_libPath = $(realpath $(LIB_PATH))
_buildDir = $(BUILD_DIR)/
_libArgs = -L$(_libPath)/build -l:lib$(_libNameLower)$(LIB_EXT)
_mainPath =  $(realpath ../main.c)

BIN_SRC_MAP = \
	$(_libNameLower)-aes_ct_cbcenc:aes_ct_cbcenc.c \
	$(_libNameLower)-aes_ct_cbcdec:aes_ct_cbcdec.c \
	$(_libNameLower)-aes_small_cbcenc:aes_small_cbcenc.c \
	$(_libNameLower)-aes_small_cbcdec:aes_small_cbcdec.c \
	$(_libNameLower)-aes_big_cbcenc:aes_big_cbcenc.c \
	$(_libNameLower)-aes_big_cbcdec:aes_big_cbcdec.c

BINARIES := $(foreach pair,$(BIN_SRC_MAP),$(firstword $(subst :, ,$(pair))))

TARGETS := $(addprefix $(_buildDir),$(BINARIES))

$(_buildDir)%:
	@name=$*; \
	outputFile=$(shell realpath $@); \
	src=$$(echo $(BIN_SRC_MAP) | tr ' ' '\n' | grep "^$$name:" | cut -d: -f2); \
	echo "Compiling $$name from $$src..."; \
	$(CC) $(CFLAGS) $(_mainPath) $$src $(INCLUDE) $(_libArgs) -o $$outputFile || exit 1 ; \


all: $(TARGETS)

clean:
	rm -f $(addprefix $(_buildDir),$(BINARIES))
	rm -f $(addprefix $(_buildDir),$(addsuffix .dwarf, $(BINARIES)))
	rm -f $(addprefix $(_buildDir),$(addsuffix .map, $(BINARIES)))

.PHONY: clean, clean-lib
