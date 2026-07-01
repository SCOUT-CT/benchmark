ARG UID=1000
ARG BINSEC_VERSION="0.10.1"
FROM ubuntu:24.04
LABEL org.opencontainers.image.source=https://github.com/scout-ct/benchmark
ARG UID
ARG BINSEC_VERSION

RUN if getent passwd ubuntu >/dev/null 2>&1; then userdel -r ubuntu || true; fi
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl ca-certificates bash git build-essential m4 unzip bubblewrap ncurses-dev\
    pkg-config rsync libgmp-dev xz-utils bzip2 python3 python3-venv file elfutils gdb \
 && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL -o /usr/local/bin/opam \
    https://github.com/ocaml/opam/releases/download/2.4.1/opam-2.4.1-x86_64-linux \
 && chmod +x /usr/local/bin/opam


ENV OPAMROOT=/opt/opam
RUN mkdir -p $OPAMROOT && chmod 777 $OPAMROOT

ENV OPAMYES=1 OPAMCONFIRMLEVEL=unsafe-yes
RUN opam init --bare --no-setup --disable-sandboxing -y

# Create a global switch (shared in $OPAMROOT)
RUN opam switch create default ocaml-base-compiler.4.14.2 -y
RUN opam install dune -y

RUN opam install dune dune-site menhir grain_dypgen ocamlgraph zarith toml
RUN opam install bitwuzla bitwuzla-cxx
RUN opam install unisim_archisec
RUN opam install curses

ENV PATH=$OPAMROOT/default/bin:$PATH

WORKDIR /tmp
RUN curl -L -O https://github.com/binsec/binsec/releases/download/${BINSEC_VERSION}/binsec-${BINSEC_VERSION}.tbz \
 && tar -xjf binsec-${BINSEC_VERSION}.tbz
WORKDIR /tmp/binsec-${BINSEC_VERSION}

RUN eval "$(opam env)" && make && make install

COPY coredump.sh /usr/local/bin/
