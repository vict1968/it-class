#!/usr/bin/env bash
set -euo pipefail

numbers=()
for _ in 1 2 3 4 5; do
    numbers+=( $(( RANDOM % 100 + 1 )) )
done

line=""
for number in "${numbers[@]}"; do
    line+="${line:+, }$number"
done

echo "Пять случайных чисел от 1 до 100:"
echo "$line"
