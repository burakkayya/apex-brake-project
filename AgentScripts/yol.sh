#!/bin/bash
# Yolların oyun gibi resmi: bash AgentScripts/yol.sh "1,3,4" bölüm "60,v" Logs/x.jpg
cd "$(dirname "$0")/.."; /c/Users/ebkay/AppData/Local/Unity/bin/unity.exe command script run --file AgentScripts/Oto.cs --entry Oto.YolCek --args "[\"$1\",$2,\"$3\",\"$4\"]" --result-only --timeout 90 2>&1 | grep -E "kare|rror|xception|\"message\"" | cut -c1-600 | head -8
