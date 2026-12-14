#!/usr/bin/env bash
set -euo pipefail

target=${1:-.}

if [[ ! -e "$target" ]]; then
  echo "Missing path: $target" >&2
  exit 1
fi

if [[ -f "$target" ]]; then
  targets=("$target")
else
  targets=()
  while IFS= read -r file; do
    targets+=("$file")
  done < <(find "$target" -type f -not -path '*/.git/*' | sort)
fi

errors=0
for file in "${targets[@]}"; do
  if grep -n $'\t' "$file" >/dev/null 2>&1; then
    echo "TAB: $file"
    errors=$((errors + 1))
  fi
  if grep -n '[[:blank:]]$' "$file" >/dev/null 2>&1; then
    echo "TRAILING: $file"
    errors=$((errors + 1))
  fi
  if [[ -n $(tail -c 1 "$file" 2>/dev/null) ]]; then
    echo "NO_FINAL_NEWLINE: $file"
    errors=$((errors + 1))
  fi
done

echo "Checked ${#targets[@]} file(s)"
exit "$((errors > 0))"
