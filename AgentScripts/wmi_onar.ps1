# Bilgisayarı yeniden başlatmadan takılan WMI'yi açar (yönetici izni ister). Önce yalnızca kilitli sağlayıcı işlemleri
# kapatılır (Windows onları kendisi yeniden açar); yetmezse WMI hizmeti ve ona bağlı, çalışmakta olan hizmetler yeniden başlatılır.
param([string]$gunluk = 'C:\Projects\ApexBrakeProject\Logs\wmi_onar.txt')
function Yaz($m) { "$(Get-Date -Format HH:mm:ss) $m" | Tee-Object -FilePath $gunluk -Append }
function Calisiyor {
    foreach ($c in 'Win32_BaseBoard', 'Win32_OperatingSystem', 'Win32_DiskDrive') {
        try { $null = Get-CimInstance $c -OperationTimeoutSec 15 -ErrorAction Stop } catch { Yaz "  $c hâlâ yanıt vermiyor"; return $false }
    }
    return $true
}
Set-Content -Path $gunluk -Value ''
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Yaz 'yönetici izni yok'; Yaz 'bitti'; exit 1 }
if (Calisiyor) { Yaz 'zaten çalışıyor'; Yaz 'bitti'; exit 0 }

Get-Process WmiPrvSE -ErrorAction SilentlyContinue | ForEach-Object {
    $id = $_.Id; try { Stop-Process -Id $id -Force -Confirm:$false -ErrorAction Stop; Yaz "WmiPrvSE $id kapatıldı" } catch { Yaz "WmiPrvSE $id kapatılamadı: $($_.Exception.Message)" }
}
Start-Sleep 3
if (Calisiyor) { Yaz 'düzeldi: sağlayıcı işlemi yenilendi'; Yaz 'bitti'; exit 0 }

$bagli = (Get-Service winmgmt).DependentServices | Where-Object Status -eq 'Running' | Select-Object -ExpandProperty Name
try { Restart-Service winmgmt -Force -ErrorAction Stop; Yaz 'WMI hizmeti yeniden başlatıldı' } catch { Yaz "hizmet yeniden başlatılamadı: $($_.Exception.Message)" }
foreach ($s in $bagli) { try { Start-Service $s -ErrorAction Stop; Yaz "$s çalışıyor" } catch { Yaz "$s başlatılamadı: $($_.Exception.Message)" } }
Start-Sleep 3
if (Calisiyor) { Yaz 'düzeldi: hizmet yenilendi' } else { Yaz 'düzelmedi' }
Yaz 'bitti'
