import sys, os, struct
# grid.py make <proje> [parça...] : grid.asm.txt | grid.py split <proje> <stl> <hedef> [parça...]
S=30000; N=12   # hücre 30 m: kemer ve kule gibi geniş modeller sığar
def parts(d, sel): return sel or sorted(f[:-9] for f in os.listdir(d) if f.endswith(".part.txt"))
def cell(i): return ((i%N)-N//2)*S, ((i//N)-N//2)*S
m, d = sys.argv[1:3]
if m=="make":
    ps=parts(d, sys.argv[3:]); L=["partdown 2",'assembly "grid" {']+[f'  use g{i} = part("{p}.part")' for i,p in enumerate(ps)]
    x0,y0=cell(0)
    for i in range(1,len(ps)):
        x,y=cell(i); L.append(f"  joint j{i} = fixed(g0.base, g{i}.base, same_way: true, offset_a: place(origin: [{x-x0}, {y-y0}, 0], z: [0, 0, 1], x: [1, 0, 0]))")
    open(d+"/grid.asm.txt","w",newline="\n").write("\n".join(L+["}",""])); print(len(ps))
else:
    ps=parts(d, sys.argv[5:]); b=open(sys.argv[3],"rb").read(); n=struct.unpack_from("<I",b,80)[0]; out=[[] for _ in ps]
    x0,y0=cell(0)
    T=[struct.unpack_from("<12f",b,84+50*k) for k in range(n)]
    for t in T:
        cx=sum(t[3::3])/3; cy=sum(t[4::3])/3   # g0 başlangıçta
        i=round(cx/S)+N*round(cy/S); ox,oy=round(cx/S)*S,round(cy/S)*S
        v=list(t)
        for k in (3,6,9): v[k]-=ox; v[k+1]-=oy
        out[i].append(struct.pack("<12fH",*v,0))
    os.makedirs(sys.argv[4],exist_ok=True)
    for p,o in zip(ps,out):
        assert o,p
        open(f"{sys.argv[4]}/{p}.stl","wb").write(b"\0"*80+struct.pack("<I",len(o))+b"".join(o))
    print(n,"tris",len(ps),"parts")
