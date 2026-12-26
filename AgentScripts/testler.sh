# testler.sh "<takım> <takım> …" <günlük> : PlayMode takımlarını sırayla çalıştırır, her birinin sonucunu günlüğe yazar
cd /c/Projects/ApexBrakeProject; : > $2
"$LOCALAPPDATA/Unity/bin/unity.exe" command script run --file AgentScripts/Oyun.cs --entry Oyun.Cik --result-only --timeout 30 > /dev/null 2>&1; sleep 4   # oyun açıkken istenen test hiç başlamaz
for t in $1; do echo "== $t" >> $2; pwsh -NoProfile -File AgentScripts/test.ps1 playmode $t 540 2>&1 | grep -v '^\s*$' | tail -60 | cut -c1-400 >> $2; done; echo BITTI >> $2
