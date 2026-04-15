#!/bin/bash

set -e

thisDir=$(pwd)
repoRootDir=$(realpath "$thisDir/..")
resultsDir=$thisDir/results
configDir=$thisDir/config

mkdir -p /tmp/mw
export WORK_DIR="/tmp/mw"

mkdir -p "$resultsDir"

reports=""

# if [ -z "$1" ]
# then
#   echo "targets' subdirectory must be provided."
#   exit 1
# else
#   targetsSubDir="targets/$1"
# fi

targets=()
# test if arg 1 is given and add targets to array
if [ -z "$1" ]
then
  mapfile -t targets < <(find build -maxdepth 1 -type f -executable -print)
else
  mapfile -t targets < <(find build -maxdepth 1 -name "$1" -print)
fi

# quit if the array is empty
if [ ${#targets[@]} -eq 0 ]
then
  echo "No targets found"
  exit 1
fi

# print targets
echo "Targets: ${targets[*]}"

# Iterate over all targets
for target in "${targets[@]}"
do
  targetName=$(basename -- "${target%.*}")

  echo "Running target ${targetName}..."

  export TESTCASE_DIRECTORY=$thisDir/testcases/$targetName
  export TARGET_NAME="$targetName"

  mkdir -p "$WORK_DIR/$targetName/work"
  mkdir -p "$WORK_DIR/$targetName/persist"

  cd "$MICROWALK_PATH"
  time dotnet Microwalk.dll "$configDir/$targetName.yml" || { exit 1; }

  cd "$CQR_GENERATOR_PATH"
  reportFile=$resultsDir/report-$targetName.sarif
  
  dotnet CiReportGenerator.dll \
          "$WORK_DIR/$targetName/persist/results/call-stacks.json" \
          "$targetName" "$reportFile" sarif dwarf "$configDir" "$repoRootDir" \
          || true

  cd "$thisDir"
  cp "$WORK_DIR"/"$targetName"/persist/results/call-stacks.txt "$resultsDir"/call-stacks-"$targetName".txt
  cp "$WORK_DIR"/"$targetName"/persist/results/call-stacks.json "$resultsDir"/call-stacks-"$targetName".json

  reports="${reports} ${reportFile}"

  echo "Running target ${targetName} successful, generated report ${reportFile}"

done

echo "Merging report files..."
cat $reports | jq -s '.[0].runs[0].results=([.[].runs[0].results]|flatten)|.[0]' > "$resultsDir/report.sarif"