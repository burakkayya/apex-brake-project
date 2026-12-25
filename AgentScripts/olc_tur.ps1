# Kısa ölçüm turu: istenirse derler ve sahneyi kurar, yarışı açar, verilen grupları sırayla ölçer ve özetler.
param([switch]$derle, [string]$ad='t', [string]$isler='1:1:orta')
Set-Location C:\Projects\ApexBrakeProject; $k='AgentScripts/calis.ps1'; $u="$env:LOCALAPPDATA\Unity\bin\unity.exe"
if($derle){ $r=pwsh -NoProfile -File $k derle | Out-String; if($r -match 'error CS'){ $r.Substring(0,[Math]::Min(1500,$r.Length)); exit 1 }; pwsh -NoProfile -File $k sahne; pwsh -NoProfile -File $k oyna; for($i=0;$i -lt 30;$i++){ Start-Sleep 2; $d=& $u command script run --file AgentScripts/Oyun.cs --entry Oyun.Durum --args '[]' --result-only --timeout 20 2>&1 | Out-String; if($d -match 'result' -and $d -notmatch '"yok'){ break } } }
$n=@($isler -split ',').Count; $null=pwsh -NoProfile -File $k olc -ad $ad -isler $isler -bekle (40*$n+20)
python -X utf8 AgentScripts/olc_ozet.py Logs/olcum/$ad.csv
Select-String -Path Logs\editor.log -Pattern 'Exception:' | Select-Object -Last 3 | ForEach-Object Line
exit 0
