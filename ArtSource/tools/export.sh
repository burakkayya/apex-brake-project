#!/bin/sh
# Kullanım: export.sh <cad komutu> <cad-kök> <hedef klasör>  → stl/<araç>_<parça>.stl (parça eksenlerinde, mm). JOBS (varsayılan 4) dışa aktarım yan yana.
CAD=$1; R=$2; mkdir -p "$3"; D=$(cd "$3" && pwd -W); mkdir -p "$D/stl"; T=$(mktemp -d); cp -r "$R/project" "$T/p"; T=$(cd "$T" && pwd -W)
ls "$T/p" | sed -n 's/\.part\.txt$//p' | xargs -P ${JOBS:-4} -I{} sh -c '"$1" "$2/p" --only "$4.part" --stl "$3/stl/$4.stl" 2>&1 | grep -E "^ERROR|Fault"; true' _ "$CAD" "$T" "$D" {}
rm -rf "$T"
