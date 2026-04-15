#! /bin/bash
CFLAGS_CMN=-"g3 -gdwarf-5"
OPT_LVL="-O0"


if [ -z ${LIB_PATH_BASE+x} ]; then 
    >&2 echo "[$(basename "$0")] Error : LIB_PATH_BASE is unset"; 
    exit 1;
else 
    echo "LIB_PATH_BASE is set to '$LIB_PATH_BASE'";
fi

if [[ -n "$1" && $1 == 'clean' ]]; then
    mapfile -t directories < <(find "$LIB_PATH_BASE" -maxdepth 1 -type d -not -path "$LIB_PATH_BASE" -print)
    for dir in "${directories[@]}"; do
        >&2 echo "Cleaning $dir ..."
        pushd "$dir" || exit 1
        if ! (make clean); then
            { >&2 echo "[$(basename "$0")] [ERROR] Unable to clean lib for $dir."; exit 1;}
        fi
        popd || exit 1
    done
else
    pushd "$LIB_PATH_BASE/BearSSL" || exit 1
        make CFLAGS="$CFLAGS_CMN $OPT_LVL -fPIC"
    popd || exit 1

    pushd "$LIB_PATH_BASE/libhydrogen" || exit 1
        # We enable the optimisations for Libhydrogen.
        # Without them, ya-cttool takes too much time for the analysis of hydro_sign
        make CFLAGS="$CFLAGS_CMN -Os -mtune=native -fno-exceptions -I."
    popd || exit 1

    pushd "$LIB_PATH_BASE/tiny-AES-c" || exit 1
        make lib CFLAGS="$CFLAGS_CMN $OPT_LVL -c"
    popd || exit 1

    pushd "$LIB_PATH_BASE/ctexamples" || exit 1
        make lib CFLAGS="$CFLAGS_CMN $OPT_LVL"
    popd || exit 1

    pushd "$LIB_PATH_BASE/kyber-static" || exit 1
        make CFLAGS="$CFLAGS_CMN -I/usr/local/opt/openssl@1.1/include"
    popd || exit 1
fi
