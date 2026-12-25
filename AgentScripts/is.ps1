# Is.cs içindeki bir işi açık Unity'de çalıştır: is.ps1 Harita '[3,2,1,0,1.0,false]' ...
param([string]$ad, [Parameter(ValueFromRemainingArguments)][string[]]$a)
Set-Location C:\Projects\ApexBrakeProject; $u="$env:LOCALAPPDATA\Unity\bin\unity.exe"
foreach ($x in $a) { $r = & $u command script run --file "AgentScripts/Is.cs" --entry "Is.$ad" --args $x --result-only --timeout 90 2>&1 | Select-String '"result"|message|error' | % { $_.Line.Trim() }; "$x $r" }
