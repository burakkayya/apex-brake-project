# video.ps1 akis | dunya <ilk> <son> <sn>
param([string]$ne='akis',[int]$ilk=1,[int]$son=17,[double]$sn=7,[string]$kayit='1,10,2450,8,8,8,8')
Set-Location C:\Projects\ApexBrakeProject; $u="$env:LOCALAPPDATA\Unity\bin\unity.exe"; $ErrorActionPreference='Continue'
$null = & $u command script run --file AgentScripts/Oyun.cs --entry Oyun.Cik --result-only --timeout 30 2>&1; Start-Sleep 4   # ölçüm oturumunda kameralar kapalıdır: temiz oturum
$sahne = $ne -eq 'akis' ? 'Main' : 'Race'
& .\AgentScripts\calis.ps1 menu -ad $sahne -gen 720 -yuk 1280
if($ne -eq 'akis'){ for($i=0;$i -lt 25;$i++){ Start-Sleep 1; if((& .\AgentScripts\calis.ps1 kayit -kayit $kayit) -match '"kayit"'){break} }; Start-Sleep 2; $e='Video.AkisBasla'; $a='[]' } else { Start-Sleep 14; $e='Video.DunyaBasla'; $a="[$ilk,$son,$($sn.ToString([Globalization.CultureInfo]::InvariantCulture))]" }
& $u command script run --file AgentScripts/Video.cs --entry $e --args $a --result-only --timeout 90 2>&1 | Select-String 'result"|error|message'
