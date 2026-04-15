# Chemins vers les sources du submodule
KYBER_PATH = ../kyber/ref
CC = /usr/bin/cc
AR ?= ar
RANLIB ?= ranlib
ARFLAGS = rcs

# On reprend les flags du Makefile original
CFLAGS += -Wall -Wextra -Wpedantic -Wmissing-prototypes -Wredundant-decls \
  -Wshadow -Wpointer-arith -O3 -fomit-frame-pointer -z noexecstack -I$(KYBER_PATH)

# Sources (on préfixe par le chemin du submodule)
SOURCES = kem.c indcpa.c polyvec.c poly.c ntt.c cbd.c reduce.c verify.c symmetric-shake.c randombytes.c
HEADERS = params.h kem.h indcpa.h polyvec.h poly.h ntt.h cbd.h reduce.c verify.h symmetric.h randombytes.h

OBJS = $(SOURCES:.c=.o)

%.o: $(KYBER_PATH)/%.c
	$(CC) $(CFLAGS) $(KYBER_CFLAGS) -c $< -o $@

all: lib

.PHONY: clean

lib: \
	libpqcrystals_fips202_ref.a \
	libpqcrystals_kyber512_ref.a \
# 	lib/libpqcrystals_kyber768_ref.a \
# 	lib/libpqcrystals_kyber1024_ref.a \


# lib/libpqcrystals_fips202_ref.a: $(KYBER_PATH)/fips202.c $(KYBER_PATH)/fips202.h
# 	mkdir -p lib
# 	$(CC) $(CFLAGS) $(KYBER_PATH)/fips202.c -o $@

libpqcrystals_fips202_ref.a: fips202.o
	$(AR) -r $@ $^
	$(RANLIB) $@

libpqcrystals_kyber512_ref.a: KYBER_CFLAGS=-DKYBER_K=2
libpqcrystals_kyber512_ref.a: $(OBJS) 
	$(AR) -r $@ $^
	$(RANLIB) $@

# lib/libpqcrystals_kyber768_ref.a: $(OBJS)
# 	mkdir -p lib
# 	$(AR) -r $@ $^
# 	$(RANLIB) $@

# lib/libpqcrystals_kyber1024_ref.a: $(OBJS)
# 	mkdir -p lib
# 	$(AR) -r $@ $^
# 	$(RANLIB) $@

clean:
	rm -f *.o
	rm -f *.a
	rm -rf lib/