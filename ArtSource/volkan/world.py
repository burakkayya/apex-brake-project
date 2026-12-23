"""python world.py <project klasörü> [yalnız: cars|props] : araçlar + çevre, tek projede yan yana (main.asm). Oyuncu aracı Magma kendi yapıtındadır."""
import sys, os
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+"/cars", H+"/props"]
d, only = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
items = []
if only != "props":
    import cars
    for i, f in enumerate(cars.ALL): items.append((f(), ((-4800, -1600, 1600, 4800)[i], -42000), "paint"))
if only != "cars":
    import props
    for f in props.ALL: p = f(); items.append((p, props.PLACES[p.key], next(iter(p.parts))))
assert len({c.key for c, _, _ in items}) == len(items)
for c, _, _ in items: c.write(d)
(c0, (x0, y0), r0) = items[0]
L = ["partdown 2", 'assembly "Volkan dünyası" {'] + [f'  use {c.key} = assembly("{c.key}.asm")' for c, _, _ in items] + [""]
L += [f"  joint {c.key}_place = fixed({c0.key}.{r0}.base, {c.key}.{r}.base, same_way: true, offset_a: place(origin: [{x-x0}, {y-y0}, 0], z: [0, 0, 1], x: [1, 0, 0]))" for c, (x, y), r in items[1:]]
open(os.path.join(d, "main.asm.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L+["}", ""]))
