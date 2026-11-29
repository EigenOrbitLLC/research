#!/bin/bash
# s9: A194192/A235458 at n=16 (k=7). A: n=14,15 calibrate vs Hardin, then 16. B: 15 calibrate, then 16.
cd "$(dirname "$0")"
( for n in 14 15 16; do /usr/bin/time -f "  wall %e s" nice -n 10 ./nta $n 7 8; done >> outA_k7.log 2>&1 ) &
( for n in 15 16; do /usr/bin/time -f "  wall %e s" nice -n 10 ./ntb $n 7 8; done >> outB_k7.log 2>&1 ) &
wait
echo DONE >> outK7.done
