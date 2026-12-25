"""Unity açılmadan kod denetimi: Unity'nin son derlemesinden kalan .rsp dosyalarıyla aynı derleyiciyi çalıştırır, çıktıyı Logs/dis altına yazar.
Kullanım: python -X utf8 AgentScripts/dis_derle.py [Racing Dunya UI ...]   (boşsa sırayla hepsi)"""
import glob, json, os, re, subprocess, sys
D = 'Library/Bee/artifacts/1900b0aE.dag/'; ED = 'C:/Unity/Editors/6000.6.9f1/Editor/Data/'
SIRA = ['Game', 'Simulation', 'Localization', 'UIKit', 'Track', 'Racing', 'Dunya', 'UI', 'Editor', 'Tests.EditMode', 'Tests.PlayMode']
KLASOR = {'Tests.EditMode': 'Assets/_Game/Tests/EditMode', 'Tests.PlayMode': 'Assets/_Game/Tests/PlayMode'}
csc = (glob.glob(ED + 'DotNetSdk/sdk/*/Roslyn/bincore/csc.dll') + glob.glob(ED + 'DotNetSdk*/**/csc.dll', recursive=True))[0]
dotnet = (glob.glob(ED + 'DotNetSdk/dotnet.exe') + glob.glob(ED + 'NetCoreRuntime/dotnet.exe'))[0]
os.makedirs('Logs/dis', exist_ok=True); bitti = set(); hata = 0
for a in (sys.argv[1:] or SIRA):
    r = D + f'ApexBrake.{a}.rsp'
    if not os.path.exists(r): print(a, 'rsp yok'); continue
    l = [x for x in open(r, encoding='utf8').read().splitlines() if not re.match(r'^"?Assets/.*\.cs"?$', x.strip()) and not re.match(r'^[-/](out|refout|analyzer|additionalfile)', x)]
    l = [re.sub(r'"?Library/Bee/artifacts/1900b0aE\.dag/(ApexBrake\.[\w.]+?)(\.ref)?\.dll"?', lambda m: f'"Logs/dis/{m[1]}.dll"' if m[1] in bitti or os.path.exists(f'Logs/dis/{m[1]}.dll') else m[0], x) for x in l]
    k = KLASOR.get(a, f'Assets/_Game/Scripts/{a}')
    # asmdef'e sonradan eklenen başvurular .rsp'de yoktur
    for d in glob.glob(k + '/*.asmdef'):
        for b in json.load(open(d, encoding='utf8'))['references']:
            if b.startswith('ApexBrake.') and not any(f'{b}.dll' in x or f'{b}.ref.dll' in x for x in l): l.append(f'-r:"Logs/dis/{b}.dll"')
    l += [f'"{p}"'.replace('\\', '/') for p in glob.glob(k + '/**/*.cs', recursive=True)] + [f'-out:"Logs/dis/ApexBrake.{a}.dll"']
    open(f'Logs/dis/{a}.rsp', 'w', encoding='utf8').write('\n'.join(l))
    o = subprocess.run([dotnet, csc, '-noconfig', f'@Logs/dis/{a}.rsp'], capture_output=True, text=True, encoding='utf8', errors='replace').stdout
    e = sorted({x for x in o.splitlines() if 'error' in x}); hata += len(e); bitti.add(f'ApexBrake.{a}'); print(a, 'tamam' if not e else f'{len(e)} hata')
    for x in e[:14]: print('  ', x.replace(os.getcwd() + os.sep, '')[:230])
    if e: break
sys.exit(hata > 0)
