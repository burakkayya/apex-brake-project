# Kaydırma ölçümlerini sırayla koşar: her satır "dünya,bölüm,metre,kaydırma,kp,kd,öngörü"
cd /c/Projects/ApexBrakeProject; U=/c/Users/ebkay/AppData/Local/Unity/bin/unity.exe
for q in "$@"; do timeout 40 $U command script run --file AgentScripts/Serit.cs --entry Serit.Basla --args "[$q]" --result-only --timeout 40 2>&1 | grep 'error CS\|Unknown'; for i in $(seq 1 16); do [ -f Logs/olcum/serit.csv ] && break; sleep 1; done; echo "== $q"; [ -f Logs/olcum/serit.csv ] && awk -F, 'NR==1||NR%2==0||NF<3' Logs/olcum/serit.csv | paste -s -d' '; done
