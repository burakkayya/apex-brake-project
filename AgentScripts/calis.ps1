# Unity'ye komut: derle, sahneyi kur, oynat ve yarıştan kareler çek.
param([string]$adim='derle', [int]$dunya=1, [int]$bolum=1, [string]$yer='60', [string]$ad='k', [double]$hiz=1.6, [int]$bekle=60, [string]$isler='', [int]$gen=780, [int]$yuk=1688, [string]$kayit='1,7,2450,6,5,4,3',[string]$egitim='false',[string]$dil='tr')
Set-Location C:\Projects\ApexBrakeProject; $u="$env:LOCALAPPDATA\Unity\bin\unity.exe"
function Betik($f,$e,$a='[]'){ for($d=0;$d -lt 25;$d++){ $r = & $u command script run --file "AgentScripts/$f.cs" --entry "$f.$e" --args $a --result-only --timeout 90 2>&1 | Select-String '"result"|message|error' | % { $_.Line.Trim() }; if("$r" -notmatch 'reachable|Unknown error|domain reload'){ break }; Start-Sleep 3 }; "$e $r" }   # derlemeden sonra sunucu birkaç saniye kapalıdır
switch ($adim) {
 'derle' { Betik Oyun Cik; Start-Sleep 1; & $u command script recompile --result-only 2>&1 | Out-Null
   for($i=0;$i -lt 20;$i++){ Start-Sleep 3; $r = & $u command script recompile_status --result-only 2>&1 | Out-String; if($r -match '"completed"|up_to_date'){break} }; $r.Substring(0,[Math]::Min(1800,$r.Length)) }
 'sahne' { Betik Is Sahne }
 'oyna' { Betik Oyun Ac '[720,1280]' }
 'cek' { Betik Oyun Cekim ("[$dunya,$bolum,`"$yer`",`"$ad`",$($hiz.ToString([Globalization.CultureInfo]::InvariantCulture))]")
   $n=($yer -split ',').Count; $t=Get-Date; while(((Get-Date)-$t).TotalSeconds -lt $bekle -and @(Get-ChildItem "Logs\oyun\${ad}_*.png").Count -lt $n){ Start-Sleep 1 }; Start-Sleep 1
   python AgentScripts/yan.py Logs/oyun/$ad.jpg @(Get-ChildItem "Logs\oyun\${ad}_*.png" | Sort { [int]($_.BaseName -split '_')[1] } | % FullName) }
 'gor' { $l=@(); foreach($q in ($isler -split ';')){ $w,$b,$y=$q -split ':'; Betik Oyun Cekim "[$w,$b,`"$y`",`"g$w`",3]"; $n=($y -split ',').Count; $t=Get-Date; while(((Get-Date)-$t).TotalSeconds -lt $bekle -and @(Get-ChildItem "Logs\oyun\g${w}_*.png").Count -lt $n){ Start-Sleep 1 }; Start-Sleep 1; $l+=@(Get-ChildItem "Logs\oyun\g${w}_*.png" | Sort { [int]($_.BaseName -split '_')[1] } | % FullName) }; python AgentScripts/tablo.py Logs/oyun/$ad.jpg ([int]$env:SUT ? $env:SUT : 6) ([int]$env:GEN ? $env:GEN : 330) @l }
 'iz' { $w,$b,$t0,$d0,$d1=$isler -split ':'; Betik Iz Basla "[$w,$b,$t0,$d0,$d1]"; $t=Get-Date; while(((Get-Date)-$t).TotalSeconds -lt $bekle -and -not ((Test-Path Logs\olcum\iz.csv) -and (Select-String -Path Logs\olcum\iz.csv -Pattern '^bitti' -Quiet))){ Start-Sleep 1 }; "{0:0} sn" -f ((Get-Date)-$t).TotalSeconds }
 'olc' { Betik Olc Basla "[`"$isler`",`"$ad`"]"; $t=Get-Date; while(((Get-Date)-$t).TotalSeconds -lt $bekle -and -not (Select-String -Path Logs\olcum\$ad.csv -Pattern '^bitti' -Quiet)){ Start-Sleep 1 }; Get-Content Logs\olcum\$ad.csv; "{0:0} sn" -f ((Get-Date)-$t).TotalSeconds }
 'menu' { Betik Oyun Menu "[`"$ad`",$gen,$yuk]" }
 'gez' { Betik Oyun Cik; Start-Sleep 2; Betik Oyun Menu "[`"Main`",$gen,$yuk]"; for($i=0;$i -lt 25;$i++){ Start-Sleep 1; $r=Betik Oyun Kayit "[$kayit,$egitim,`"$dil`"]"; if($r -match 'kayit'){break} }; $r; Start-Sleep 2; & $PSCommandPath tur -ad $ad -isler $isler -bekle $bekle; & $PSCommandPath hata }
 'acilis' { Betik Oyun Cik; Start-Sleep 2; Betik Oyun Menu "[`"Main`",$gen,$yuk]"; Start-Sleep 14; Betik Oyun Acilis "[`"$ad`"]"; Start-Sleep 7; python AgentScripts/tablo.py Logs/menu/$ad.jpg 6 330 @(Get-ChildItem "Logs\menu\${ad}_*.png" | % FullName) }
 'kayit' { Betik Oyun Kayit "[$kayit,$egitim,`"$dil`"]" }
 'tur' { Betik Oyun Tur "[`"$isler`",`"$ad`"]"; $t=Get-Date; while(((Get-Date)-$t).TotalSeconds -lt $bekle -and -not (Test-Path "Logs\menu\${ad}_bitti.txt")){ Start-Sleep 1 }
   python AgentScripts/tablo.py Logs/menu/$ad.jpg ([int]$env:SUT ? $env:SUT : 6) ([int]$env:GEN ? $env:GEN : 330) @(Get-ChildItem "Logs\menu\${ad}_*.png" | Sort { [int]($_.BaseName -split '_')[-1] } | % FullName) }
 'hata' { Select-String -Path Logs\editor.log -Pattern "^\w*Exception: |error CS|Shader error|\[Dunya\]" | Select -Last 3 | % { $_.Line.Substring(0,[Math]::Min(230,$_.Line.Length)) } }
}
