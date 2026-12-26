#!/usr/bin/env bash
# Пробные кадры, строго по одному (каждый берёт 3–4 ГБ памяти): tools/try.sh "spring side" "winter top" …
P=$(cd "$(dirname "$0")/.." && pwd); O=${O:-t}; mkdir -p "$P/tools/out/$O"
one(){ set -- $1; L="$P/tools/out/$O/$1-$2.log"
nice -n 15 flatpak run --filesystem="$P" --command=blender org.blender.Blender --background --factory-startup --python-exit-code 1 --python "$P/tools/${T:-home}.py" -- "$P/tools/out/$O" "$1" "$2" "${N:-16}" "${S:-0.3}" >"$L" 2>&1 && echo "$1 $2 ok" || { echo "$1 $2 FAIL"; grep -E 'Error|line [0-9]' "$L" | tail -4; }; }
export -f one; export P T N S O
printf '%s\n' "$@" | xargs -P1 -I{} bash -c 'one "{}"'
