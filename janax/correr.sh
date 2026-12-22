#!/usr/bin/env bash
# Builds murcielago.jsm with the assembler of Janax OS and runs it there.
#   JANAXSO=<Janax OS folder> bash janax/correr.sh <seed> <maps per cabin> <folds> <cabins>
# It works in its own folder, $JANAXSO/hiperespacio, and changes nothing else.
set -eu
: "${JANAXSO:?JANAXSO: the folder of Janax OS}"
aqui=$(cd "$(dirname "$0")" && pwd)
so=$(cd "$JANAXSO" && pwd); d="$so/hiperespacio"; b="$d/build"
mkdir -p "$b" "$d/casa"
cp "$aqui/murcielago.jsm" "$d/"
export JANAX_SIN_VENTANA=1
JANAX_REMOS=1 bash "$so/so/herramientas/armar.sh" "$so/so/build/janaxos.exe" "$b" "$d/murcielago.jsm" 2>/dev/null
args=()
for i in $(seq 1 "$4"); do
  cp "$b/murcielago.bin" "$b/m$i.bin"
  python -c "import struct, sys; sys.stdout.buffer.write(struct.pack('<QQQ', $1 + $i - 1, $2, $3))" > "$b/m$i.datos"
  args+=("$(cygpath -m "$b/m$i.bin")")
done
JANAX_ARCHIVOS="$(cygpath -m "$d/casa")" JANAX_CAMBIO=24 JANAX_REMOS=$4 "$so/so/build/janaxos.exe" "${args[@]}"
