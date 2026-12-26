#!/bin/bash
# Yeni arabaların oyun ışığında resmi: bash AgentScripts/oto.sh "sehir,kar:0" "arkayan,onyan" Logs/x.jpg 4 [sahne dünyası] [fren dolu kir]
cd "$(dirname "$0")/.."; U=/c/Users/ebkay/AppData/Local/Unity/bin/unity.exe
$U command script run --file AgentScripts/Oto.cs --entry Oto.Cek --args "[\"${K:-Assets/_Game/Resources/Dunya}\",\"$1\",\"$2\",\"$3\",$4,${5:-1},\"$6\"]" --result-only --timeout 45 2>&1 | grep -E "kare|rror|xception|\"message\"" | head -8
