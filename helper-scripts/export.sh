#!/bin/bash

cttbench -c config/binsec.yaml -c config/mw.yaml -c config/ya-cttool.yaml export -p results/run_cbcbigdec || exit 1
cttbench -c config/latex.yaml build-latex -p results/run_cbcbigdec