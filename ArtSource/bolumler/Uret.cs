// Bölüm tasarlayıcı: dünya karakterine göre pist önerir, oyunun kendi TrackLayoutCheck kurallarından geçmeyeni atar, en iyisini seçer.
// Ağırlıklar: [R60 90°, R40 90°, R25 90°, 45°, 180°, rampa, tümsek, daralma]. Dünya 1'in ölçülmüş pistleri değişmez.
using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Text; using System.Text.Json; using System.Threading.Tasks;
using ApexBrake.Game;
static class Uret
{
    static readonly string[] Str = { PieceIds.Straight25, PieceIds.Straight50, PieceIds.Straight100 };
    static void Gap(List<string> o, int m) { while (m >= 100) { o.Add(Str[2]); m -= 100; } if (m >= 50) { o.Add(Str[1]); m -= 50; } if (m >= 25) o.Add(Str[0]); }
    static List<string> Try(Random r, double[] w, int level, int nObs)
    {
        var o = new List<string> { Str[2] }; int kindPrev = -1, turn = 0; double head = 0; var need = new List<int>();
        if (level >= 3) need.Add(7); if (level >= 4) need.Add(5); if (level >= 5) need.Add(2); if (level >= 7) need.Add(4);
        var kinds = new List<int>(need); var a = (double[])w.Clone();
        if (level <= 2) a[2] = a[4] = a[5] = a[7] = 0; else if (level == 3) a[2] = a[4] = a[5] = 0; else if (level < 7) a[4] = 0;
        a[4] = Math.Min(a[4], 1.2); double sum = a.Sum();
        while (kinds.Count < nObs) { double x = r.NextDouble() * sum; int k = 0; while (k < 7 && (x -= a[k]) > 0) k++; if (k == 4 && kinds.Count(q => q == 4) > 1) continue; if (k == 5 && kinds.Count(q => q == 5) > 3) continue; kinds.Add(k); }
        kinds = kinds.OrderBy(_ => r.Next()).ToList();
        for (int i = 0; i < kinds.Count; i++)
        {
            int k = kinds[i]; bool c = k <= 4; int g = i == 0 ? 0 : new[] { 25, 25, 50, 50, 75 }[r.Next(5)];
            double deg = k == 3 ? 45 : k == 4 ? 180 : 90; int s = Math.Abs(head) < 1 ? (r.Next(2) == 0 ? 1 : -1) : (r.NextDouble() < .72 ? -Math.Sign(head) : Math.Sign(head));
            if (k == 5) g = i == 0 ? 0 : 75; if (kindPrev == 7 && c) g = Math.Max(g, 50); if (c && turn == s && g < 50) g = 50;
            if (i > 0) Gap(o, g); string d = s > 0 ? "R" : "L";
            o.Add(k switch { 0 => $"Corner{d}90_R60", 1 => $"Corner{d}90_R40", 2 => $"Corner{d}90_R25", 3 => $"Corner{d}45_R{(r.Next(2) == 0 ? 60 : 40)}", 4 => $"Corner{d}180_R35", 5 => PieceIds.Ramp, 6 => PieceIds.Bump, _ => level >= 6 && r.Next(2) == 0 ? PieceIds.Narrow2_60 : PieceIds.Narrow3_60 });
            if (c) { head += s * deg; turn = s; } else turn = 0; kindPrev = k;
        }
        Gap(o, 75); return o;
    }
    static void Main(string[] arg)
    {
        string root = arg[0]; var J = JsonDocument.Parse(File.ReadAllText(root + "/ArtSource/bolumler/dunyalar.json")).RootElement; var res = new string[J.GetArrayLength()][][]; int N = res.Length;
        Parallel.For(1, N, new ParallelOptions { MaxDegreeOfParallelism = 3 }, w =>
        {
            var W = J[w].GetProperty("agirlik").EnumerateArray().Select(e => e.GetDouble()).ToArray(); var used = new HashSet<string>(); res[w] = new string[10][]; var r = new Random(1000 + w);
            for (int l = 1; l <= 10; l++)
            {
                double target = 1130 + l * 27; double best = 1e9; int n = 9 + (l + 1) / 2 + (l == 10 ? 1 : 0); if (l >= 9) n = 14; 
                for (int t = 0, ok = 0; t < 400000 && ok < 60; t++)
                {
                    var p = Try(r, W, l, n); var d = new LevelDef(w + 1, l, p); if (Math.Abs(d.LengthMeters - target) > 110) continue; if (TrackLayoutCheck.Violations(d).Count > 0) continue; ok++;
                    // karakter: istenen oranlara yakınlık, aynı engelin peş peşe gelmemesi, yayılmış ayak izi
                    var ob = p.Where(q => PieceIds.Shape(q).IsObstacle).Select(q => q.Replace("CornerL", "CornerR")).ToList(); double rep = 0; for (int i = 1; i < ob.Count; i++) if (ob[i] == ob[i - 1]) rep++;
                    double sc = Math.Abs(d.LengthMeters - target) / 40 + rep * 1.5 - ob.Distinct().Count() * .8; if (used.Contains(string.Join(",", p))) continue; if (sc < best) { best = sc; res[w][l - 1] = p.ToArray(); }
                }
                if (res[w][l - 1] == null) throw new Exception($"dünya {w + 1} bölüm {l}: pist bulunamadı"); used.Add(string.Join(",", res[w][l - 1]));
            }
        });
        res[0] = Enumerable.Range(1, 10).Select(l => LevelCatalog.Get(1, l).Pieces.ToArray()).ToArray();
        var sb = new StringBuilder("// ArtSource/bolumler/Uret.cs üretir; elle değiştirme. Her pist TrackLayoutCheck'ten geçmiştir.\nnamespace ApexBrake.Game\n{\n    public static partial class LevelCatalog\n    {\n        /// <summary>Dünya 2 ve sonrası: [dünya − 2][bölüm − 1] parça dizileri.</summary>\n        static readonly string[][][] MoreWorlds =\n        {\n");
        var js = new List<object>();
        for (int w = 0; w < N; w++)
        {
            var e = J[w]; if (w > 0) sb.Append($"            // {w + 1} — {e.GetProperty("ad").GetString()}: {e.GetProperty("karakter").GetString()}\n            new[]\n            {{\n"); var L = new List<object>();
            for (int l = 1; l <= 10; l++)
            {
                var d = new LevelDef(w + 1, l, res[w][l - 1]); var v = TrackLayoutCheck.Violations(d); if (v.Count > 0) throw new Exception(v[0]); var nm = e.GetProperty("bolum")[l - 1].GetString().Split('|');
                if (w > 0) sb.Append($"                /* {l} {nm[0]}, {d.LengthMeters:0} m */ new[] {{ {string.Join(", ", d.Pieces.Select(q => '"' + q + '"'))} }},\n");
                var ev = nm[1].Split(',', StringSplitOptions.RemoveEmptyEntries); string ek(int i) => nm.Length > i ? nm[i] : ""; L.Add(new { bolum = l, ad = nm[0], uzunluk = Math.Round(d.LengthMeters), engel = TrackLayoutCheck.ObstacleCount(d), olaylar = ev.Select((q, i) => new { tur = q, yer = Math.Round(ev.Length == 1 ? .55 : .38 + .4 * i, 2), yan = (l + i) % 2 == 0 ? 1 : -1 }), gok = ek(2), manzara = ek(3).Split(',', StringSplitOptions.RemoveEmptyEntries), doga = ek(4), parcalar = d.Pieces });
            }
            if (w > 0) sb.Append("            },\n"); js.Add(new { key = e.GetProperty("key").GetString(), ad = e.GetProperty("ad").GetString(), karakter = e.GetProperty("karakter").GetString(), bolumler = L });
        }
        sb.Append("        };\n    }\n}\n"); File.WriteAllText(root + "/Assets/_Game/Scripts/Game/LevelCatalog.Worlds.cs", sb.ToString());
        File.WriteAllText(root + "/ArtSource/bolumler/bolumler.json", JsonSerializer.Serialize(js, new JsonSerializerOptions { WriteIndented = false, Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping }));
        foreach (dynamic q in js) Console.WriteLine($"{q.ad}: " + string.Join(" ", ((List<object>)q.bolumler).Select(b => { dynamic x = b; return $"{x.uzunluk}/{x.engel}"; })));
    }
}
