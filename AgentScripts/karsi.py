# Eski ve yeni sürümün aynı bölümden çekimlerini yan yana koyar, ardına yeni oyun akışını ekler; ses yenidendir.
# karsi.py <çıktı.mp4> <dünya,dünya,...> [akış.mp4 ...]
import sys, subprocess, os, importlib.util
K = 'Logs/video'; sp = importlib.util.spec_from_file_location('v', 'AgentScripts/video.py'); sys_argv = sys.argv; sys.argv = ['x']; v = importlib.util.module_from_spec(sp); sp.loader.exec_module(v); sys.argv = sys_argv
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
son = ['-c:v', 'libx264', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '160k']
cikti, dunyalar, akis = sys.argv[1], sys.argv[2].split(','), sys.argv[3:]; l = []
v.etiket('ESKİ', f'{K}/_e.png'); v.etiket('YENİ', f'{K}/_y.png')
for w in dunyalar:
    p = f'{K}/_k{w}.mp4'; l.append(p)
    ff('-i', f"{K}/{os.environ.get('ESKI', 'eski')}/d{w}.mp4", '-i', f'{K}/d{w}.mp4', '-i', f'{K}/_e.png', '-i', f'{K}/_y.png', '-filter_complex',
       '[0:v]scale=720:1280,setsar=1[a];[1:v]scale=720:1280,setsar=1[b];[a][2:v]overlay=(W-w)/2:H-h-26[a2];[b][3:v]overlay=(W-w)/2:H-h-26[b2];[a2][b2]hstack[v]', '-map', '[v]', '-map', '1:a', '-shortest', '-crf', '25', *son, p)
for i, a in enumerate(akis):
    p = f'{K}/_a{i}.mp4'; l.append(p)
    ff('-i', a, '-filter_complex', '[0:v]split[x][y];[x]scale=1440:1280:force_original_aspect_ratio=increase,crop=1440:1280,gblur=sigma=26,eq=brightness=-0.18[x2];[y]scale=720:1280[y2];[x2][y2]overlay=(W-w)/2:0,setsar=1[v]', '-map', '[v]', '-map', '0:a', '-crf', '25', *son, p)
open(f'{K}/_l.txt', 'w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in l))
ff('-f', 'concat', '-safe', '0', '-i', f'{K}/_l.txt', '-c', 'copy', '-movflags', '+faststart', cikti)
for p in l + [f'{K}/_e.png', f'{K}/_y.png', f'{K}/_l.txt']: os.remove(p)
print(cikti, os.path.getsize(cikti) // 1024, 'KB')
