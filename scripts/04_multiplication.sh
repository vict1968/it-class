#!/usr/bin/env bash
set -euo pipefail

echo "Таблица умножения 5x5:"
for (( row=1; row<=5; row++ )); do
    line=""
    for (( col=1; col<=5; col++ )); do
        printf -v cell "%3d" $(( row * col ))
        line+="$cell"
    done
    echo "$line"
done
