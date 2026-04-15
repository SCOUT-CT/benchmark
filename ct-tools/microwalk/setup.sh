#!/bin/bash

set -e

thisDir=$(pwd)

mapfile -t targets < <(find build -maxdepth 1 -type f -executable -print)

# quit if the array is empty
if [ ${#targets[@]} -eq 0 ]
then
  >&2 echo "No targets found"
  exit 1
fi

cd "$MAP_GENERATOR_PATH" || { echo "Cannot cd to map generator path ($MAP_GENERATOR_PATH)."; exit 1; }
for target in "${targets[@]}"
do
    echo "Source file (executable) : $thisDir/$target"
    dotnet MapFileGenerator.dll "$thisDir/$target" "$thisDir/$target.map"
    dwarfdump -l "$thisDir/$target" > "$thisDir/$target.dwarf"
done
