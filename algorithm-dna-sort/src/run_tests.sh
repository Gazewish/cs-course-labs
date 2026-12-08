#!/bin/bash
set -e
cd "/mnt/d/Antigravity/算法设计与分析课程设计/src"

echo "=== Compiling with gcc -std=c99 -O2 -Wall -Wextra ==="
gcc -std=c99 -O2 -Wall -Wextra -o dna_sort dna_sort.c
echo "Compile OK!"

echo ""
echo "=== Test 1: Textbook Sample (OJ mode) ==="
./dna_sort --oj << 'EOF'
10 6
AACATGAAGG
TTTTGGCCAA
TTTGGCCAAA
GATCAGATTT
CCCGGGGGGA
ATCGATGCAT
EOF

echo ""
echo "=== Test 2: Stability Test (same inversion counts) ==="
printf "2\n4 6\nCGAT\nGACT\nACGT\nCATG\nTGCA\nCTAG\n0\n" | ./dna_sort

echo ""
echo "=== Test 3: Boundary Tests (n=1 & all same/ordered/reversed) ==="
printf "2\n1 3\nT\nA\nC\n0\n" | ./dna_sort
printf "2\n8 4\nTTGGCCAA\nAACCGGTT\nAAAAAAAA\nTGCATGCA\n0\n" | ./dna_sort

echo ""
echo "=== Test 4: Invalid Input Robustness Test ==="
printf "2\n4 2\nACGTX\nAC\nACGT\nTGca\nTGCA\n0\n" | ./dna_sort

echo ""
echo "=== Test 5: Interactive Detail Mode on Textbook Sample ==="
printf "2\n10 6\nAACATGAAGG\nTTTTGGCCAA\nTTTGGCCAAA\nGATCAGATTT\nCCCGGGGGGA\nATCGATGCAT\n0\n" | ./dna_sort

echo ""
echo "=== Test 6: Performance Benchmark ==="
./dna_sort --bench
