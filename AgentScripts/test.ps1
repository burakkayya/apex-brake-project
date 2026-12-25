# EditMode / PlayMode testleri: test.ps1 editor|playmode [süzgeç] [saniye]; sonuç dosyasından okunur
param([string]$mod='editor',[string]$suz='',[int]$bekle=560)
Set-Location C:\Projects\ApexBrakeProject; $u="$env:LOCALAPPDATA\Unity\bin\unity.exe"; $x="$env:USERPROFILE\AppData\LocalLow\ApexBrake\Apex Brake\TestResults.xml"
$a=@('command','test','run','--mode',$mod,'--async-tests','--result-only'); if($suz){$a+=@('--filter',$suz)}; $b=Get-Date; & $u @a 2>&1 | Out-String | Out-Null
while(((Get-Date)-$b).TotalSeconds -lt $bekle){ Start-Sleep 3; if((Test-Path $x) -and (Get-Item $x).LastWriteTime -gt $b){ Start-Sleep 4; Copy-Item $x "Logs\$mod.xml" -Force; python -X utf8 AgentScripts/sonuc.py "Logs/$mod.xml"; exit } }
"süre doldu"
