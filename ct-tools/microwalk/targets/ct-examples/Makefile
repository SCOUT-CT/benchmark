CC = gcc
LD = gcc


LIB_NAME = ctexamples
ifeq ($(strip $(LIB_PATH_BASE)),)
$(error Environment variable LIB_PATH_BASE is empty or not defined)
endif
LIB_PATH = $(LIB_PATH_BASE)/$(LIB_NAME)
INCLUDE = -I$(LIB_PATH)
LIB_EXT = .a
BUILD_DIR = ../../build
_libPath = $(realpath $(LIB_PATH))
_mainPath =  $(realpath ../main.c)
_buildDir = $(BUILD_DIR)/
_libArgs = -L$(_libPath) -l:lib$(LIB_NAME)$(LIB_EXT)

#CFLAGS = -g -fno-inline -fno-split-stack -Wl,-rpath,$(_libPath)
CFLAGS = -g -fno-inline -fno-split-stack 

thisDir=$$(pwd)
mainDir=$$(realpath "$(thisDir)/../..")
configDir=$(mainDir)/config

BIN_SRC_MAP = \
	$(LIB_NAME)-math_multct:math_multct.c \
	$(LIB_NAME)-math_multnonct1:math_multnonct1.c \
	$(LIB_NAME)-math_multnonct2:math_multnonct2.c \
	$(LIB_NAME)-math_multnonct3:math_multnonct3.c \
	$(LIB_NAME)-math_sqmct:math_sqmct.c \
	$(LIB_NAME)-math_sqmnonct:math_sqmnonct.c \
	$(LIB_NAME)-passwordct:passwordct.c \
	$(LIB_NAME)-passwordnonct:passwordnonct.c \
	$(LIB_NAME)-sbox:sbox.c \
	$(LIB_NAME)-overapproximation:overapproximation.c

BINARIES := $(foreach pair,$(BIN_SRC_MAP),$(firstword $(subst :, ,$(pair))))

TARGETS := $(addprefix $(_buildDir),$(BINARIES))

$(_buildDir)%:
	@name=$*; \
	outputFile=$(shell realpath $@); \
	src=$$(echo $(BIN_SRC_MAP) | tr ' ' '\n' | grep "^$$name:" | cut -d: -f2); \
	echo "Compiling $$name from $$src..."; \
	$(CC) $(CFLAGS) $(_mainPath) $$src $(INCLUDE) $(_libArgs) -o $$outputFile;

all: $(TARGETS)

clean:
	rm -f $(addprefix $(_buildDir),$(BINARIES))
	rm -f $(addprefix $(_buildDir),$(addsuffix .dwarf, $(BINARIES)))
	rm -f $(addprefix $(_buildDir),$(addsuffix .map, $(BINARIES)))

.PHONY: clean, clean-lib
