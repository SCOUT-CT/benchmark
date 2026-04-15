#!/bin/bash

mapfile -t directories < <(find targets/* -maxdepth 1 -type d -print)

for dir in "${directories[@]}"; do
  pushd "$dir" || exit 1
  if ! (make clean); then
  { echo "[ERROR] with directectory $dir."; exit 1;}
  fi
  if ! (make clean-lib); then
  { echo "[ERROR] with directectory $dir."; exit 1;}
  fi
  popd || exit 1
done