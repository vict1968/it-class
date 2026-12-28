#!/usr/bin/env bash
set -euo pipefail

echo "Информация о системе:"
echo "ОС: $(uname -s) $(uname -r)"
echo "Архитектура: $(uname -m)"
echo "Узел: $(uname -n)"
