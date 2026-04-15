CC = gcc
LD = gcc
CFLAGS = -g -fno-inline -fno-split-stack 
LIB_NAME = hydrogen
ifeq ($(strip $(LIB_PATH_BASE)),)
$(error Environment variable LIB_PATH_BASE is empty or not defined)
endif
LIB_PATH = $(LIB_PATH_BASE)/lib$(LIB_NAME)
LIB_EXT = .a
BUILD_DIR = ../../build
INCLUDE = -I$(LIB_PATH)

_libNameLower = $$(echo $(LIB_NAME) | tr '[:upper:]' '[:lower:]')
_libPath = $(realpath $(LIB_PATH))
_mainPath =  $(realpath ../main.c)
_buildDir = $(BUILD_DIR)/
_libArgs = -L$(_libPath) -l:lib$(_libNameLower)$(LIB_EXT)

thisDir=$$(pwd)
mainDir=$$(realpath "$(thisDir)/../..")
configDir=$(mainDir)/config

BIN_SRC_MAP = \
	$(LIB_NAME)-sign:sign.c

BINARIES := $(foreach pair,$(BIN_SRC_MAP),$(firstword $(subst :, ,$(pair))))

TARGETS := $(addprefix $(_buildDir),$(BINARIES))

$(_buildDir)%:
	@name=$*; \
	outputFile=$(shell realpath $@); \
	src=$$(echo $(BIN_SRC_MAP) | tr ' ' '\n' | grep "^$$name:" | cut -d: -f2); \
	echo "Compiling $$name from $$src..."; \
	$(CC) $(CFLAGS) $(_mainPath) $$src $(INCLUDE) $(_libArgs) -o $$outputFile || exit 1 ;

all: $(TARGETS)

clean:
	rm -f $(addprefix $(_buildDir),$(BINARIES))
	rm -f $(addprefix $(_buildDir),$(addsuffix .dwarf, $(BINARIES)))
	rm -f $(addprefix $(_buildDir),$(addsuffix .map, $(BINARIES)))

.PHONY: clean, clean-lib
