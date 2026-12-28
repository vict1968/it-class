#!/usr/bin/env bash
set -euo pipefail

count=10
numbers=(0 1)
while (( ${#numbers[@]} < count )); do
    last=$(( ${#numbers[@]} - 1 ))
    prev=$(( last - 1 ))
    numbers+=( $(( numbers[last] + numbers[prev] )) )
done

line=""
for number in "${numbers[@]}"; do
    line+="${line:+, }$number"
done

echo "Первые ${count} чисел Фибоначчи:"
echo "$line"
