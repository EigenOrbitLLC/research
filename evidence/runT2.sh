#!/bin/bash
# C fixed counts for k=4..6 (k=3 n<=300 came from runT.sh before it was stopped) -> outT.log
cd "$(dirname "$0")"
{ for n in $(seq 3 78); do echo "$n 4"; done; for n in $(seq 4 42); do echo "$n 5"; done; for n in $(seq 4 27); do echo "$n 6"; done; } |
  xargs -P 4 -L 1 nice -n 10 ./tri >> outT.unsorted
sort -t= -k3,3n -k2,2n outT.unsorted > outT.log; echo done $(wc -l < outT.log)
