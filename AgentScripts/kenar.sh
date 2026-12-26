# kenar.sh <ad> <dünya> <bölüm> <araba> <yön -1|1> : gevşek kenarda sürüş kareleri
cd /c/Projects/ApexBrakeProject; U="$LOCALAPPDATA/Unity/bin/unity.exe"; rm -f Logs/menu/$1_kn*
pwsh -NoProfile -File AgentScripts/calis.ps1 gez -ad $1 -kayit "$2,$3,2450,6,5,4,3" -egitim false -isler "araba:$4@1.4" -bekle 30 2>&1 | grep -E "error|Exception" | tail -2 | cut -c1-200
"$U" command script run --file AgentScripts/Anlar.cs --entry Anlar.Kenar --args "[\"$1\",$5]" --result-only --timeout 60 2>&1 | grep -E 'error' | cut -c1-160
for i in $(seq 1 45); do grep -q bitti Logs/menu/$1_kn.txt 2>/dev/null && break; sleep 1; done; sleep 1; cat Logs/menu/$1_kn.txt
GEN=360 python AgentScripts/tablo.py Logs/menu/$1_kn.jpg 3 330 $(ls Logs/menu/$1_kn*.png | sort -V)
