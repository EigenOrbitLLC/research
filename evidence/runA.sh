#!/bin/bash
# Program A: k=6 n=11..14 (check vs A235457), then n=15..; k=7 n=8..14 check, then 15,16
cd "$(dirname "$0")"
for n in 11 12 13 14 15 16 17; do /usr/bin/time -f "  wall %e s" nice -n 10 ./nta $n 6 8; done >> outA_k6.log 2>&1 &
for n in 8 9 10 11 12 13 14 15; do /usr/bin/time -f "  wall %e s" nice -n 10 ./nta $n 7 8; done >> outA_k7.log 2>&1 &
wait
