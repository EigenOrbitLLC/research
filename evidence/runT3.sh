#!/bin/bash
# s7: C fixed counts for k=3, n=301..500 -> outT3.log
cd "$(dirname "$0")"
seq 500 -1 301 | xargs -P 8 -I{} nice -n 10 ./tri {} 3 > outT3.unsorted
sort -t= -k2,2n outT3.unsorted > outT3.log; echo done $(wc -l < outT3.log)
