#!/usr/bin/env bash
set -euo pipefail

echo "Факториалы чисел от 1 до 7:"
for (( n=1; n<=7; n++ )); do
    fact=1
    for (( i=2; i<=n; i++ )); do
        fact=$(( fact * i ))
    done
    echo "${n}! = ${fact}"
done
