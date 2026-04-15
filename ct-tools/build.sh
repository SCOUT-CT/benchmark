#!/bin/bash

_base_pwd=$(pwd)

if [ -z ${LIB_PATH_BASE+x} ]; then 
    >&2 echo "[$(basename "$0")] Error : LIB_PATH_BASE is unset"; 
    exit 1;
else 
    echo "LIB_PATH_BASE is set to '$LIB_PATH_BASE'";
fi

if [[ -z $1 ]]; then
  >&2 echo "[$(basename "$0")] [ERROR] arg1 must be defined."
  exit 1
fi

if ! stat "$1" >& /dev/null; then
  >&2 echo "[$(basename "$0")] [ERROR] $1 does not exist."
fi

build_targets() {
  mapfile -t directories < <(find targets/* -maxdepth 1 -type d -print)

  >&2 echo "FOUND : [$(basename "$0")] ${directories[*]}"

  mkdir -p build

  for dir in "${directories[@]}"; do
    pushd "$dir" || exit 1
    if ! (make clean && make all); then
    { >&2 echo "[$(basename "$0")] [ERROR] with directectory $dir."; exit 1;}
    fi
    popd || exit 1
  done

  >&2 echo "[$(basename "$0")] Build script end."
}

if ! ("$LIB_PATH_BASE"/build.sh); then
    >&2 echo "[$(basename "$0")] [ERROR] Libs compiling error"
    exit 1
fi

cd "$1" || exit 1
  build_targets
cd "$_base_pwd" || exit 1