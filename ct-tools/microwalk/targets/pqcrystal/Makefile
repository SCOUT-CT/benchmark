CC = gcc
LD = gcc


LIB_NAME = pqcrystals_kyber512_ref
ifeq ($(strip $(LIB_PATH_BASE)),)
$(error Environment variable LIB_PATH_BASE is empty or not defined)
endif
LIB_PATH = $(LIB_PATH_BASE)/kyber-static
INCLUDE = -I$(LIB_PATH)
LIB_EXT = .a
BUILD_DIR = ../../build
_libPath = $(realpath $(LIB_PATH))
_mainPath =  $(realpath ../main.c)
_buildDir = $(BUILD_DIR)/
_libArgs = -L$(_libPath) -l:lib$(LIB_NAME)$(LIB_EXT) -l:libpqcrystals_fips202_ref.a

#CFLAGS = -g -fno-inline -fno-split-stack -Wl,-rpath,$(_libPath)
CFLAGS = -g

thisDir=$$(pwd)
mainDir=$(realpath "$(thisDir)/../..")
configDir=$(mainDir)/config

BIN_SRC_MAP = \
	$(LIB_NAME)-kyber:kyber.c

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
