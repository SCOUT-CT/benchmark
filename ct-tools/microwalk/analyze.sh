#!/bin/bash

set -e

thisDir=$(pwd)
resultsDir=$thisDir/results
configDir=$thisDir/config

mkdir -p /tmp/mw
export WORK_DIR="/tmp/mw"

if stat "$resultsDir" >& /dev/null; then
  rm -rf "$resultsDir"
fi
mkdir "$resultsDir"

# test if arg 1 is given and add targets to array
if [ -z "$1" ]
then
  >&2 echo "[ERROR] Arg 1 must be defined."
  exit 1
fi

# quit if the provided arg is not a target
if ! [ -f "$1" ]
then
  >&2 echo "[ERROR] Target not found"
  exit 1
fi

target=$1

# print targets
echo "Target: ${target}"

targetName=$(basename -- "${target%.*}")

if ! [ -f "$configDir/$targetName.yaml" ]
then
  >&2 echo "[ERROR] configuration not found."
  exit 1
fi

echo "Running target ${targetName}..."

export TESTCASE_DIRECTORY=$thisDir/testcases/$targetName
export TARGET_NAME="$targetName"

mkdir -p "$WORK_DIR/$targetName/work"
mkdir -p "$WORK_DIR/$targetName/persist"

cd "$MICROWALK_PATH"
# time dotnet Microwalk.dll "$configDir/$targetName.yaml" || { exit 1; }

/usr/bin/time -f '{"max_rss": %M, "elapsed_time": %e}' \
              -o "$resultsDir/run_stats.json" \
              dotnet Microwalk.dll "$configDir/$targetName.yaml" || { exit 1; }

cd "$thisDir"
cp "$WORK_DIR"/"$targetName"/persist/results/call-stacks.txt "$resultsDir"/call-stacks-"$targetName".txt
cp "$WORK_DIR"/"$targetName"/persist/results/call-stacks.json "$resultsDir"/call-stacks-"$targetName".json

echo "Running target ${targetName} successful."



