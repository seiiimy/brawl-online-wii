#!/bin/bash
v=$1; shift
cd /c/BrawlLab/v-$v || exit 9
export MAKEFLAGS=-j4
env "$@" bash game-code/build.sh
echo "$v exit $?"
