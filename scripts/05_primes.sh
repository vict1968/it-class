#!/usr/bin/env bash
set -euo pipefail

is_prime() {
    local n=$1 d
    if (( n < 2 )); then
        return 1
    fi
    for (( d=2; d*d<=n; d++ )); do
        if (( n % d == 0 )); then
            return 1
        fi
    done
    return 0
}

primes=()
for (( n=2; n<=50; n++ )); do
    if is_prime "$n"; then
        primes+=("$n")
    fi
done

line=""
for prime in "${primes[@]}"; do
    line+="${line:+, }$prime"
done

echo "Простые числа до 50:"
echo "$line"
