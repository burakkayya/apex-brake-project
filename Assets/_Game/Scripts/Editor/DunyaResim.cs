using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using ApexBrake.Dunya;
using ApexBrake.Game;
using ApexBrake.Track;

namespace ApexBrake.Editor
{
    /// <summary>
    /// Menü resimlerini oyunun kendi dünyalarından çeker: garajın arkasındaki manzara (<see cref="GarajPozu"/>) ve bölüm haritasının tepeden
    /// görünüşü. Sonuç Resources/UI/Dunya altına yazılır.
    /// </summary>
    public static class DunyaResim
    {
        const string Hedef = "Assets/_Game/Resources/UI/Dunya/";

        sealed class Sahne : System.IDisposable
        {
            public DunyaPaketi Paket; public DunyaSahnesi S; public TrackPath Yol; public Camera Kam; public Light Gunes; public TrackBuilder Tb;
            public Sahne(int dunya, int bolum)
            {
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                var lib = AssetDatabase.LoadAssetAtPath<PieceLibrary>(AssetDatabase.GUIDToAssetPath(AssetDatabase.FindAssets("t:PieceLibrary").First()));
                Tb = new GameObject("Track").AddComponent<TrackBuilder>(); var parca = LevelCatalog.Get(dunya, bolum).Pieces; Tb.BuildFromIds(parca, lib); Yol = Tb.Path;
                foreach (var r in Tb.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
                Paket = DunyaPaketi.Yukle(dunya); S = DunyaSahnesi.Kur(Tb.transform, Paket, bolum, Yol, parca);
                Gunes = new GameObject("Gunes").AddComponent<Light>(); Gunes.type = LightType.Directional; Gunes.shadows = LightShadows.Soft; Gunes.gameObject.AddComponent<UniversalAdditionalLightData>(); Gunes.transform.rotation = Quaternion.LookRotation(-S.Bolum.Gunes);
                Kam = new GameObject("Kamera").AddComponent<Camera>(); var kd = Kam.gameObject.AddComponent<UniversalAdditionalCameraData>(); kd.renderPostProcessing = false; kd.antialiasing = AntialiasingMode.None; S.KamerayaBagla(Kam);
            }
            public void Dispose() { if (S != null) { S.Temizle(); Object.DestroyImmediate(S.gameObject); } Paket.Dispose(); }
        }

        /// <summary>İki kat büyük çizip küçültür (düzgün kenar) ve jpg yazar.</summary>
        static void Yaz(Camera k, int gen, int yuk, string yol, int kalite = 90)
        {
            var b = new RenderTexture(new RenderTextureDescriptor(gen * 2, yuk * 2, RenderTextureFormat.ARGB32, 24) { sRGB = true, msaaSamples = 4 }) { filterMode = FilterMode.Bilinear }; var kucuk = new RenderTexture(new RenderTextureDescriptor(gen, yuk, RenderTextureFormat.ARGB32, 0) { sRGB = true });
            k.targetTexture = b; k.Render(); k.Render(); Graphics.Blit(b, kucuk); var t = new Texture2D(gen, yuk, TextureFormat.RGB24, false); RenderTexture.active = kucuk; t.ReadPixels(new Rect(0, 0, gen, yuk), 0, 0); t.Apply(); RenderTexture.active = null;
            Directory.CreateDirectory(Path.GetDirectoryName(yol)); File.WriteAllBytes(yol, t.EncodeToJPG(kalite)); k.targetTexture = null; Object.DestroyImmediate(b); Object.DestroyImmediate(kucuk); Object.DestroyImmediate(t);
        }

        // ---- garaj ----------------------------------------------------------------

        /// <summary>Bölümde yolun düz ve düzlük olduğu yerler (m).</summary>
        static List<float> Duzler(TrackPath y)
        {
            var l = new List<float>();
            for (float s = 60f; s < y.TotalLength - 60f; s += 10f)
            {
                bool iyi = y.HalfWidthAt(s) > 6.5f; float y0 = y.PointAt(s, 0f).y;
                for (float d = -16f; d <= 16f && iyi; d += 4f) iyi = Mathf.Abs(y.CurvatureAt(s + d)) < .002f && Mathf.Abs(y.PointAt(s + d, 0f).y - y0) < .06f;
                if (iyi) { l.Add(s); s += 30f; }
            }
            return l;
        }

        static float Poz(Sahne q, float s)
        {
            var f = q.Yol.ForwardAt(s); f.y = 0f; float yon = Quaternion.LookRotation(f).eulerAngles.y; q.Kam.aspect = GarajPozu.Oran; GarajPozu.Kamera(q.Kam, q.Yol.PointAt(s, -1.2f), Quaternion.Euler(0f, yon, 0f)); q.S.Canlandir(3f, 0f); return yon;
        }

        /// <summary>Aday yerler: her biri küçük resim olarak Logs/garaj altına.</summary>
        public static string GarajAday(int dunya, string bolumler, int enCok)
        {
            string o = "";
            foreach (int b in bolumler.Split(',').Select(int.Parse))
                using (var q = new Sahne(dunya, b))
                {
                    var l = Duzler(q.Yol); int n = Mathf.Min(enCok, l.Count);
                    for (int i = 0; i < n; i++) { float s = l[Mathf.FloorToInt((i + .5f) * l.Count / n)]; Poz(q, s); Yaz(q.Kam, 240, 320, $"Logs/garaj/{dunya:00}_{b:00}_{s:0000}.jpg", 85); }
                    o += $"{b}:{l.Count} ";
                }
            return o;
        }

        /// <summary>Seçilen yer tam boy çekilir; yönü garaj.txt'ye yazılır.</summary>
        public static string Garaj(int dunya, int bolum, float s)
        {
            using (var q = new Sahne(dunya, bolum))
            {
                float yon = Poz(q, s); string ad = q.Paket.Anahtar; Yaz(q.Kam, 1080, 1440, Hedef + ad + "_garaj.jpg", 88);
                string y = Hedef + "garaj.txt"; var l = File.Exists(y) ? File.ReadAllLines(y).Where(x => x.Length > 3 && x.Split(' ')[0] != ad).ToList() : new List<string>(); l.Add($"{ad} {bolum} {yon.ToString("0.###", CultureInfo.InvariantCulture)} {s:0}"); l.Sort(); File.WriteAllText(y, string.Join("\n", l) + "\n"); return l.Last();
            }
        }

        // ---- harita ---------------------------------------------------------------

        const float En = 780f, Boy = 1688f, Metre = 167f, M = Metre / En, Egim = 62f;   // piksel başına metre; kameranın yatayla açısı
        static readonly float Z = M / Mathf.Sin(Egim * Mathf.Deg2Rad);
        static Vector3 Px(float x, float y, float h = 0f) => new Vector3((x - En / 2f) * M, h, -(y - Boy / 2f) * Z);

        /// <summary>Yolun orta çizgisi: durakların (390 × 844 çizim) içinden geçer, köşeleri yuvarlak.</summary>
        static List<Vector2> Cizgi()
        {
            var k = new List<Vector2> { new Vector2(136f, Boy + 60f), new Vector2(136f, 1280f) }; float y = 1280f;
            for (int r = 0; r < 5; r++, y -= 232f) { float a = r % 2 == 0 ? 196f : 584f, b = 780f - a; if (r > 0) k.Add(new Vector2(a, y)); k.Add(new Vector2(r == 4 ? b + 60f : b, y)); }
            k.Add(new Vector2(644f, -60f));
            var l = new List<Vector2> { k[0] }; const float R = 72f;
            for (int i = 1; i + 1 < k.Count; i++)
            {
                Vector2 g = (k[i - 1] - k[i]).normalized, c = (k[i + 1] - k[i]).normalized, a = k[i] + g * R, b = k[i] + c * R;
                for (int j = 0; j <= 10; j++) { float t = j / 10f, u = 1f - t; l.Add(u * u * a + 2f * u * t * k[i] + t * t * b); }
            }
            l.Add(k[k.Count - 1]); var s = new List<Vector2>(); for (int i = 0; i + 1 < l.Count; i++) { int n = Mathf.Max(1, Mathf.CeilToInt((l[i + 1] - l[i]).magnitude / 12f)); for (int j = 0; j < n; j++) s.Add(Vector2.Lerp(l[i], l[i + 1], j / (float)n)); }
            s.Add(l[l.Count - 1]); return s;
        }

        struct Aday { public DunyaNesne N; public DunyaModel M; public float R, Boy, On, Yuk, Yukseklik; public bool Deniz; }

        static float Uzak(List<Vector2> y, Vector2 p) { float e = 1e9f; foreach (var q in y) { float dx = q.x - p.x, dy = (q.y - p.y) * Z / M, d = dx * dx + dy * dy; if (d < e) e = d; } return Mathf.Sqrt(e) * M; }

        /// <param name="kiyi">Kıyı şeridinin eni (piksel); 0 ise deniz yok.</param>
        public static string Harita(int dunya, int bolum, int tohum, float kiyi, float gunes, bool kaydet, bool sehir = false)
        {
            using (var q = new Sahne(dunya, bolum))
            {
                var b = q.S.Bolum; var r = new System.Random(tohum); float F(float a, float c) => a + (c - a) * (float)r.NextDouble(); var yol = Cizgi(); const float hw = 37f * M;
                // kendi modelleri: bölümde nerede duruyorlarsa oradaki yönleriyle
                var hepsi = new List<Aday>();
                foreach (var o in b.Nesneler)
                {
                    if (o.Tur != 0) continue; var m = q.Paket.Model(o.Model); float gx = m.Boyut.x * o.Olcek.x, gz = m.Boyut.z * o.Olcek.z, gy = m.Boyut.y * o.Olcek.y, en = Mathf.Max(gx, gz), dar = Mathf.Min(gx, gz);
                    var yk = q.S.Zemin.EnYakin(o.Konum.x, o.Konum.z); float zy = q.S.Zemin.ZeminY(o.Konum.x, o.Konum.z, yk), h = o.Konum.y - zy; bool suda = b.SuY > -50f && zy < b.SuY - .2f && Mathf.Abs(o.Konum.y - b.SuY) < 1.5f;
                    if (en > 34f || en < .8f || gy > (sehir ? 78f : 48f) || dar < en * .12f || yk.D < yk.Hw + 1.6f || yk.D > 70f || !suda && Mathf.Abs(h) > 2.2f) continue; if (suda && kiyi <= 0f) continue;
                    var yone = o.Donus * Vector3.forward; var p = q.S.Zemin.Nokta(yk.S, 0f) - o.Konum; hepsi.Add(new Aday { N = o, M = m, R = Mathf.Sqrt(gx * gz) * .5f, Boy = en, Yukseklik = gy, On = Mathf.Atan2(p.x, p.z) * Mathf.Rad2Deg - Mathf.Atan2(yone.x, yone.z) * Mathf.Rad2Deg, Yuk = suda ? 0f : Mathf.Clamp(h, -1.5f, .3f), Deniz = suda });
                }
                q.S.Temizle(); Object.DestroyImmediate(q.S.gameObject); q.S = null;
                // zemin
                var kok = new GameObject("Harita"); var z = new DunyaOrgu(); const float K = 30f; int nx = 32, ny = 64; var ko = new Vector2[nx + 1, ny + 1]; float D(float x, float y) => .5f * Mathf.Sin(x * .011f + 1.3f + tohum) * Mathf.Cos(y * .0095f) + .3f * Mathf.Sin(x * .021f + y * .017f) + .2f * Mathf.Sin(y * .037f - x * .029f); float Ky(float y) => kiyi + 9f * Mathf.Sin(y * .021f) + 6f * Mathf.Sin(y * .047f + 2f);
                for (int i = 0; i <= nx; i++) for (int j = 0; j <= ny; j++) ko[i, j] = new Vector2((i - 3) * K + F(-10f, 10f), (j - 4) * K + F(-10f, 10f));
                void Uc(Vector2 a, Vector2 c, Vector2 d) { var o = (a + c + d) / 3f; float t = Mathf.Clamp01(.5f + D(o.x, o.y) * .9f + F(-.16f, .16f)); var k = Color.Lerp(b.Zemin1, b.Zemin2, t) * F(.95f, 1.05f); if (kiyi > 0f && o.x < Ky(o.y) + 40f) k = Kum(b) * F(.96f, 1.04f); z.Uc(Px(a.x, a.y), Px(c.x, c.y), Px(d.x, d.y), k); }
                for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) { Uc(ko[i, j], ko[i + 1, j], ko[i, j + 1]); Uc(ko[i + 1, j], ko[i + 1, j + 1], ko[i, j + 1]); }
                if (kiyi > 0f)
                    for (float y = -120f; y < Boy + 120f; y += 24f)
                    {
                        float a = Ky(y), c = Ky(y + 24f); z.Dort(Px(a - 5f, y, .06f), Px(a, y, .06f), Px(c - 5f, y + 24f, .06f), Px(c, y + 24f, .06f), new Color(.9f, .95f, .95f));
                        for (float x = -90f; x < kiyi; x += 24f) { float x0 = Mathf.Min(x, a - 5f), x1 = Mathf.Min(x + 24f, a - 5f), x2 = Mathf.Min(x, c - 5f), x3 = Mathf.Min(x + 24f, c - 5f); Color Su() => Color.Lerp(new Color(.005f, .30f, .42f), new Color(.03f, .52f, .58f), Mathf.Clamp01((x + 24f) / Mathf.Max(1f, kiyi)) * .7f + F(0f, .3f)); z.Uc(Px(x0, y, .05f), Px(x1, y, .05f), Px(x2, y + 24f, .05f), Su()); z.Uc(Px(x1, y, .05f), Px(x3, y + 24f, .05f), Px(x2, y + 24f, .05f), Su()); }
                    }
                // yol, kenar, kesik çizgi
                for (int i = 0; i + 1 < yol.Count; i++)
                {
                    Vector2 a = yol[i], c = yol[i + 1], A = Dik(yol, i), C = Dik(yol, i + 1); void Serit(float l0, float l1, float h, Color k) => z.Dort(Px(a.x + A.x * l0, a.y + A.y * l0, h), Px(a.x + A.x * l1, a.y + A.y * l1, h), Px(c.x + C.x * l0, c.y + C.y * l0, h), Px(c.x + C.x * l1, c.y + C.y * l1, h), k);
                    Serit(-50f, 50f, .08f, Color.Lerp(b.Zemin1, b.Yol, .45f)); Serit(-41f, 41f, .10f, b.Kenar * .9f); Serit(-36f, 36f, .12f, b.Yol * F(.97f, 1.04f)); if (i % 4 < 2) Serit(-1.8f, 1.8f, .14f, b.Kenar * .95f);
                }
                var mz = Mal("DunyaNesne"); mz.EnableKeyword("_ZEMIN"); var zm = z.Bitir("Zemin"); Ciz(kok.transform, zm, mz, false);
                // modeller: önce büyükler
                var mn = Mal("DunyaNesne"); var kons = new List<Vector3>(); int say = 0; if (kaydet && tohum < 0) return string.Join(" ", hepsi.Select(x => x.M.Ad).Distinct().Where(x => Doga(x)).Select(x => x.Substring(x.IndexOf('/') + 1)).OrderBy(x => x)); var tur = hepsi.GroupBy(x => x.N.Model).Select(g => g.ToArray()).ToArray(); var ozet = new Dictionary<string, int>();
                void Dene(Aday[][] g, int deneme, float bosluk, int modelBasi, float pay, float buyut = 1f, int enCok = 9999, bool orman = false)
                {
                    if (g.Length == 0) return; var kac = new Dictionary<int, int>(); int kon = 0;
                    for (int i = 0; i < deneme && kon < enCok; i++)
                    {
                        var h = g[r.Next(g.Length)]; var a = h[r.Next(h.Length)]; kac.TryGetValue(a.N.Model, out int kc); if (kc >= modelBasi) continue; var p = new Vector2(F(-20f, En + 20f), F(-20f, Boy + 60f)); float bu = buyut * F(.9f, 1.12f), kr = a.R * bu, by = a.Boy * bu; if (orman && D(p.x * 1.7f + 400f, p.y * 1.7f) + F(-.35f, .35f) < -.12f) continue;
                        if (a.Deniz ? p.x > Ky(p.y) - 14f - kr / M : kiyi > 0f && p.x < Ky(p.y) + 12f + kr / M) continue; if (!a.Deniz && Uzak(yol, p) < hw + 1.2f + by * pay) continue;
                        if (a.Yukseklik * bu > 7f && !a.Deniz) { float ust = a.Yukseklik * bu * Mathf.Cos(Egim * Mathf.Deg2Rad) / M; if (Uzak(yol, p - new Vector2(0f, ust * .5f)) < hw + kr * .8f || Uzak(yol, p - new Vector2(0f, ust)) < hw + kr * .8f) continue; }   // çatısı yolu örtmesin
                        float my = (p.y - Boy / 2f) * Z / M; bool dolu = false; foreach (var c in kons) { float dx = (c.x - p.x) * M, dy = (c.y - my) * M; if (dx * dx + dy * dy < Mathf.Pow(c.z + kr + bosluk, 2f)) { dolu = true; break; } } if (dolu) continue;
                        kons.Add(new Vector3(p.x, my, kr)); kac[a.N.Model] = kc + 1; say++; kon++; ozet.TryGetValue(a.M.Ad, out int oz); ozet[a.M.Ad] = oz + 1;
                        // ön yüz kameraya; ağaç, kaya gibi küçükler rastgele döner
                        float yaw = a.Boy > 5.5f ? 180f - a.On + 90f * (r.Next(5) == 0 ? (r.Next(2) == 0 ? 1 : -1) : 0) : F(0f, 360f); var t = new GameObject(a.M.Ad).transform; t.SetParent(kok.transform, false); t.localPosition = Px(p.x, p.y, a.Yuk); t.localRotation = a.Boy > 5.5f ? Quaternion.Euler(0f, yaw, 0f) : Quaternion.Euler(0f, yaw, 0f) * a.N.Donus; t.localScale = a.N.Olcek * bu;
                        foreach (var pr in a.M.Parcalar) { var c = Ciz(t, pr.Mesh, mn, true); c.localPosition = pr.Pivot; }
                    }
                }
                Aday[][] Sec(float lo, float hi, bool su, int doga = -1) => tur.Select(g => g.Where(a => a.Deniz == su && a.Boy >= lo && a.Boy < hi && (doga < 0 || Doga(a.M.Ad) == (doga == 1))).ToArray()).Where(g => g.Length > 0).ToArray();
                if (kiyi > 0f) Dene(Sec(2.5f, 34f, true), 500, 7f, 3, .5f, 1.3f);
                Dene(Sec(15f, 34f, false, 0), 6000, .8f, sehir ? 4 : 2, .5f, sehir ? .9f : 1.05f, sehir ? 70 : 30); Dene(Sec(8f, 15f, false, 0), 6000, .8f, 2, .5f, 1.3f, 34);
                Dene(Sec(3.5f, 16f, false, 1), 9000, -.2f, 40, .5f, 1.55f, 260, true); Dene(Sec(3.5f, 8f, false, 0), 3000, .9f, 2, .5f, 1.35f, 40); Dene(Sec(1.6f, 3.5f, false, 1), 5000, .3f, 16, .5f, 1.7f, 150, true); Dene(Sec(2f, 3.5f, false, 0), 1500, 1.5f, 1, .5f, 1.4f, 25);
                // ışık ve kamera
                if (gunes > 0f) { b.Gunes = Quaternion.Euler(0f, 0f, 0f) * new Vector3(-.55f, 1.05f, -.35f).normalized; b.GunesSiddeti = Mathf.Max(b.GunesSiddeti, gunes); b.GunesYuksekligi = Mathf.Max(b.GunesYuksekligi, .5f); }
                b.SisYogunlugu = 0f; b.Islak = false; using (var isik = new DunyaIsigi(b, b.Hamlar.Length > 0, 512))
                {
                    q.Gunes.transform.rotation = Quaternion.LookRotation(-b.Gunes); var k = q.Kam; k.orthographic = true; k.orthographicSize = Metre * Boy / En / 2f; k.aspect = En / Boy; k.nearClipPlane = 1f; k.farClipPlane = 900f; k.cullingMask = ~0; k.layerCullDistances = new float[32]; k.backgroundColor = Color.black; k.transform.rotation = Quaternion.Euler(Egim, 0f, 0f); k.transform.position = k.transform.rotation * Vector3.back * 320f;
                    var u = (UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline; float uz = u.shadowDistance; int kas = u.shadowCascadeCount; u.shadowDistance = 640f; u.shadowCascadeCount = 1; try { Yaz(k, (int)En, (int)Boy, kaydet ? Hedef + q.Paket.Anahtar + "_harita.jpg" : $"Logs/harita/{q.Paket.Anahtar}.jpg", 88); } finally { u.shadowDistance = uz; u.shadowCascadeCount = kas; }
                }
                Object.DestroyImmediate(kok); Object.DestroyImmediate(zm); Object.DestroyImmediate(mz); Object.DestroyImmediate(mn); return $"{q.Paket.Anahtar} {b.Ad}: {say} nesne, {ozet.Count} çeşit; " + string.Join(" ", hepsi.Select(x => x.M.Ad).Distinct().Where(x => !Doga(x)).Select(x => x.Substring(x.IndexOf('/') + 1)).OrderBy(x => x));
            }
        }

        static readonly string[] _doga = { "agac", "cam", "mese", "palmiye", "kavak", "hus", "kaktus", "mantar", "kristal", "cali", "kaya", "cicek", "akasya", "hurma", "yucca", "egrelti", "kiraz", "selvi", "servi", "mercan", "dikit", "ladin", "tas_", "bambu", "sogut", "funda", "cinar", "guz", "ardic", "cam_", "obek", "yaprak", "ot_", "kutuk", "bush", "tree", "pine", "rock" };
        static readonly string[] _degil = { "camp", "cambaz", "camasir", "ev", "arac", "karavan", "servis", "sogutma", "tank", "kamyon", "tabela", "masa", "bank", "havuz", "kasa", "stant", "tezgah" };
        static bool Doga(string ad) { ad = ad.Substring(ad.IndexOf('/') + 1); return _doga.Any(ad.Contains) && !_degil.Any(ad.Contains); }
        static Color Kum(DunyaBolum b) => Color.Lerp(new Color(.72f, .55f, .32f), b.Zemin1, .15f);
        static Vector2 Dik(List<Vector2> y, int i) { var t = (y[Mathf.Min(i + 1, y.Count - 1)] - y[Mathf.Max(i - 1, 0)]).normalized; return new Vector2(-t.y, t.x); }
        static Material Mal(string g) => new Material(DunyaIsigi.Golge(g)) { hideFlags = HideFlags.DontSave };
        static Transform Ciz(Transform e, Mesh m, Material mt, bool golge) { var go = new GameObject(m.name); go.transform.SetParent(e, false); go.AddComponent<MeshFilter>().sharedMesh = m; var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = mt; r.shadowCastingMode = golge ? ShadowCastingMode.On : ShadowCastingMode.Off; return go.transform; }
    }
}
