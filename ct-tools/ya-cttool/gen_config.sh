#!/bin/bash

CONFIG_PATH=config

if [ -z "$1" ]
then
  >&2 echo "[ERROR] Arg 1 must be defined."
  exit 1
fi

confFile="$CONFIG_PATH/$1.yaml" 

cat <<EOF>"$confFile"
min_consolidation_threshold: 10
max_consolidation_threshold: 10000
source_code_dirs:
  - /bench-libs/
  - targets/
hooks:
  plugin: ""
  symbol_names: []
EOF