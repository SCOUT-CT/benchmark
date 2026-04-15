#!/bin/bash

CONFIG_PATH=config

if [ -z "$1" ]
then
  >&2 echo "[ERROR] Arg 1 must be defined."
  exit 1
fi

confFile="$CONFIG_PATH/$1.yaml" 

echo "checkct_stats_file: $1.toml" > "$confFile"
echo "sse_depth: 20000" >> "$confFile"
echo "sse_script: checkct/$1.cfg" >> "$confFile"
echo "sse_timeout: 240" >> "$confFile"