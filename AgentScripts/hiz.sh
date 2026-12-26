# hiz.sh "<dünya,bölüm,araba> ..." : yarışta kare süresi ve üçgen
cd /c/Projects/ApexBrakeProject; U="$LOCALAPPDATA/Unity/bin/unity.exe"
for q in $1; do IFS=, read w b c <<< "$q"
pwsh -NoProfile -File AgentScripts/calis.ps1 gez -ad hiz -kayit "$w,$b,2450,6,5,4,3" -egitim false -isler "araba:$c@1.2" -bekle 20 >/dev/null 2>&1
"$U" command script run --file AgentScripts/Hiz.cs --entry Hiz.Olc --args "[\"$w\",150]" --result-only --timeout 60 2>&1 | grep -E 'error' | cut -c1-300
for i in $(seq 1 50); do grep -q bitti Logs/olcum/hiz_$w.txt 2>/dev/null && break; sleep 1; done; echo "== $q"; cat Logs/olcum/hiz_$w.txt; done
