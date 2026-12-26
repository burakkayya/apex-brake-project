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

        // ---- dünya kartı ve açılış: yolda yeni arabalar ------------------------------------------

        static GameObject Araba(Sahne q, int no, float s, float yan, float fren = 0f, float don = 0f)
        {
            var kok = new GameObject("Araba"); kok.transform.SetPositionAndRotation(q.Yol.PointAt(s, yan), Quaternion.LookRotation(q.Yol.ForwardAt(s)) * Quaternion.Euler(0f, don, 0f)); kok.transform.localScale = Vector3.one * DunyaAraba.Olcek;
            var a = DunyaAraba.Vitrin(kok.transform, q.Paket, no, q.S.Bolum.Far); a.TekerDondur(s * .37f); a.Goster(fren, .6f); return kok;
        }

        static void KartPozu(Sahne q, float s)
        {
            Vector3 y = q.Yol.PointAt(s, 0f), f = q.Yol.ForwardAt(s); f.y = 0f; f.Normalize(); var k = y - f * 7.6f + Vector3.up * 2.9f; q.Kam.fieldOfView = 47f; q.Kam.nearClipPlane = .3f; q.Kam.transform.SetPositionAndRotation(k, Quaternion.LookRotation(y + f * 16f + Vector3.up * 6.2f - k)); q.S.Canlandir(3f, 0f);
        }

        static void KartCek(Sahne q, float s, int gen, int yuk, string yol)
        {
            var l = new List<GameObject> { Araba(q, 0, s + 2.6f, -1.8f), Araba(q, 1, s + 10f, 2.7f), Araba(q, 2, s + 21f, -2.2f), Araba(q, 3, s + 31f, 1.6f) };
            KartPozu(q, s); Yaz(q.Kam, gen, yuk, yol, 90); foreach (var g in l) Object.DestroyImmediate(g);
        }

        static void AcilisCek(Sahne q, float s, int no, int gen, int yuk, string yol)
        {
            var g = Araba(q, no, s, -.6f, 0f, 0f); var g2 = Araba(q, (no + 1) % 5, s - 9.5f, 2.6f); Vector3 y = q.Yol.PointAt(s, -.6f), f = q.Yol.ForwardAt(s); f.y = 0f; f.Normalize(); var r = new Vector3(f.z, 0f, -f.x);
            var k = y + f * 6.3f - r * 3.1f + Vector3.up * 1.15f; q.Kam.fieldOfView = 58f; q.Kam.nearClipPlane = .3f; q.Kam.transform.SetPositionAndRotation(k, Quaternion.LookRotation(y + Vector3.up * 1.9f - k)); q.S.Canlandir(3f, 0f); Yaz(q.Kam, gen, yuk, yol, 90); Object.DestroyImmediate(g); Object.DestroyImmediate(g2);
        }

        /// <summary>Kart (ya da açılış) için aday yerler: Logs/kart altına küçük resimler.</summary>
        public static string KartAday(int dunya, string bolumler, int enCok, bool acilis)
        {
            string o = "";
            foreach (int b in bolumler.Split(',').Select(int.Parse))
                using (var q = new Sahne(dunya, b))
                {
                    var l = Duzler(q.Yol); int n = Mathf.Min(enCok, l.Count); o += $"{b}:{l.Count} ";
                    for (int i = 0; i < n; i++) { float s = l[Mathf.FloorToInt((i + .5f) * l.Count / n)]; string ad = $"Logs/kart/{dunya:00}_{b:00}_{s:0000}.jpg"; if (acilis) AcilisCek(q, s, 0, 270, 480, ad); else KartCek(q, s, 252, 276, ad); }
                }
            return o;
        }

        public static string Kart(int dunya, int bolum, float s) { using (var q = new Sahne(dunya, bolum)) { KartCek(q, s, 336, 368, Hedef + q.Paket.Anahtar + "_kart.jpg"); return q.Paket.Anahtar; } }
        public static string Acilis(int dunya, int bolum, float s, int araba) { using (var q = new Sahne(dunya, bolum)) { AcilisCek(q, s, araba, 720, 1280, "Assets/_Game/Resources/UI/acilis.jpg"); return "ok"; } }

        // ---- dünya adası ----------------------------------------------------------

        // arkada manzara | üç bina | ağaçlar | önde duranlar | su var mı
        static readonly Dictionary<string, string> _adalar = new Dictionary<string, string>
        {
            ["pist"] = "donme_dolap|pit_binasi kontrol_kulesi tribun_kivrik|mese kavak akcaagac|saat_kulesi heykel_lastik siralama_panosu|",
            ["kar"] = "dag_sivri|ucgen_ev kayak_oteli kahve_evi|cam_karli cam_mavi cam_karli_ulu||", ["col"] = "masa_dag|kubbeli_ev kervansaray ruzgar_kuleli_ev|kaktus_dev kaktus yucca||",
            ["orman"] = "selale_dev|orman_evi su_degirmeni yangin_kulesi|cam_uzun mese_guz cam_mavi||", ["sahil"] = "koy_kasabasi|kiyi_evleri sahil_oteli dondurmaci|palmiye_orta palmiye_ikiz muz||su",
            ["liman"] = "dev_vincler|ambar_tugla kontrol_kulesi balik_hali|||su", ["dag"] = "yilan_yol|yayla_evi dag_sapeli gecit_hani|ladin karacam_altin ladin_genis||",
            ["volkan"] = "yanardag_dev|bazalt_ev yanardag_gozlemevi lav_garaji|volkan_cami kor_agaci yanik_agac||", ["otoyol"] = "kablolu_viyaduk|akaryakit trafik_merkezi dinlenme_tesisi|cinar_oto akca_sari_oto akca_kizil_oto||",
            ["kanyon"] = "tren_koprusu|istasyon tren_su_kulesi kanyon_oteli|ardic_k kavak_sari_k cam_k||", ["sanayi"] = "silo_sehri|fabrika celikhane rafineri|cinar_s sari_agac_s pas_agac_s||",
            ["metropol"] = "deko_siluet|merkez_gar merdivenli_blok tiyatro_m|cinar_m kiraz_m gingko_m||", ["maden"] = "kristal_zirve|kuyu_kulesi kirici madenci_dukkani|cam_md yesil_agac_md hus_md||",
            ["yeralti"] = "kristal_katedral|mantar_evleri maden_asansoru kaya_kapisi|dikit_obek isik_agaci_turkuaz kaya_sutunu||", ["neon"] = "neon_silueti|eriste_evi kapsul_otel oyun_salonu|kiraz_neon palmiye_neon mor_agac_n||",
            ["uzay"] = "halkali_gezegen|yasam_kubbesi inis_kulesi silindir_us|turkuaz_agac mor_kure_agac mercan_agac||",
        };
        // şehir: önde kumsal, arkada bina sırası ve kuleler (ad x z ölçek y)
        const string AdaSehir = "rowhouse_red -16.6 -9.2 1 0;rowhouse_cream -9.3 -9.2 1 0;walkup_corner .6 -9.2 1 0;cinema 13.2 -10.4 1 0;tower_marina -13.6 -20 .27 0;tower_garden -5.4 -20.4 .25 0;tower_navy 3.6 -20.4 .27 0;tower_blue 12.6 -20.2 .26 0;tree_blossom -15.4 -1.8 .9 0;tree_round -4 -1.8 .9 0;tree_autumn 8 -2 .9 0;promenade -16.4 11 1 0;promenade -8.2 11 1 0;promenade 0 11 1 0;promenade 8.2 11 1 0;promenade 16.4 11 1 0;palm_tall -14 13 1 -.4;palm_tall 5.4 13.2 1.1 -.4;palm_tall 17.4 12.6 .95 -.4;beach_set -9.6 13.9 1.1 -.4;beach_set .6 14.2 1.1 -.4;lifeguard 11 13.6 .9 -.4;sailboat -9.4 21 .85 -1.1;speedboat 5.6 21.4 1 -1.1";

        /// <summary>Menüdeki dünya adası: köşeleri pahlı bir dünya parçası, yolunda yeni arabalar. Siyah ve beyaz zeminde iki resim yazar; saydamlığı AgentScripts/ada.py çıkarır.</summary>
        public static string Ada(int dunya, int bolum)
        {
            using (var q = new Sahne(dunya, bolum))
            {
                var b = q.S.Bolum; string ad = q.Paket.Anahtar; var P = q.Paket; var r = new System.Random(5 + dunya); float F(float a, float c) => a + (c - a) * (float)r.NextDouble(); string eksik = "";
                var no = new Dictionary<string, int>(); for (int i = 0; i < P.ModelSayisi; i++) { string m = P.ModelAdi(i); no[m.Substring(m.LastIndexOf('/') + 1)] = i; }
                // modelin yola bakan yüzü: bölümlerdeki yerleşiminden
                var on = new Dictionary<int, float>(); var kucuk = new List<int>();
                foreach (var o in b.Nesneler)
                {
                    var yk = q.S.Zemin.EnYakin(o.Konum.x, o.Konum.z); var yone = o.Donus * Vector3.forward; var d = q.S.Zemin.Nokta(yk.S, 0f) - o.Konum; if (!on.ContainsKey(o.Model)) on[o.Model] = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg - Mathf.Atan2(yone.x, yone.z) * Mathf.Rad2Deg;
                    if (o.Tur != 0 || kucuk.Contains(o.Model) || Doga(P.ModelAdi(o.Model))) continue; var bo = P.Model(o.Model).Boyut; if (bo.x > 3f && bo.x < 11f && bo.z < 9f && bo.y > 2.4f && bo.y < 10f && yk.D > yk.Hw + 3f) kucuk.Add(o.Model);
                }
                q.S.Temizle(); Object.DestroyImmediate(q.S.gameObject); q.S = null;
                var kok = new GameObject("Ada").transform; var yuz = DunyaYol.Al(ad); var z = new DunyaOrgu(); bool sehir = ad == "sehir"; var t = sehir ? null : _adalar[ad].Split('|'); bool su = sehir || t[4] == "su"; Color z1 = b.Zemin1, z2 = b.Zemin2;
                Vector3 V(float x, float y, float zz) => new Vector3(x, y, -zz);      // yerleşimde z izleyiciye doğru
                void Duvar(Vector3 a, Vector3 c, float y0, float y1, Color k) { Vector3 A = a, C = c; A.y = C.y = y1; Vector3 A0 = A, C0 = C; A0.y = C0.y = y0; var dis = (a + c) * .5f; dis.y = 0f; var n = Vector3.Cross(A0 - A, C - A); if (Vector3.Dot(n, dis) >= 0f) z.Dort(A, C, A0, C0, k, 0, false); else z.Dort(C, A, C0, A0, k, 0, false); }
                void Sekiz(float w, float z0, float zs, float kose, float y0, float h, Color ust, Color yan)
                {
                    var l = new[] { V(-w + kose, y0, zs), V(w - kose, y0, zs), V(w, y0, zs - kose), V(w, y0, z0 + kose * .3f), V(w - kose * .3f, y0, z0), V(-w + kose * .3f, y0, z0), V(-w, y0, z0 + kose * .3f), V(-w, y0, zs - kose) };
                    var o = V(0f, y0, (z0 + zs) * .5f); for (int i = 0; i < 8; i++) { z.Uc(o, l[i], l[(i + 1) % 8], ust); Duvar(l[i], l[(i + 1) % 8], y0 - h, y0, yan * F(.95f, 1.05f)); }
                }
                bool ot = z1.g > z1.r * 1.15f && z1.g > z1.b * 1.3f; Color toprak = ot ? new Color(.266f, .184f, .133f) : z1 * .46f, alt = ot ? new Color(.153f, .109f, .076f) : z1 * .22f;
                Sekiz(21f, -25f, su ? 10.6f : 25f, su ? .4f : 3f, 0f, 1.5f, z1, su ? new Color(.55f, .50f, .42f) : z1 * .86f); Sekiz(21f, -25f, 25f, 3f, -1.5f, 1.6f, toprak, toprak); Sekiz(19.4f, -23.4f, 23.2f, 3f, -3.1f, 1.8f, alt, alt);
                for (int i = 0; i < 16; i++)
                {
                    float x = F(-17f, 17f), y = su || i % 3 == 0 ? F(-8f, -2f) : F(11f, 21f), c = F(1.6f, 3.4f); var k = Color.Lerp(z1, z2, i % 2 == 0 ? .8f : .35f) * F(.96f, 1.08f); var o = V(x, .02f + i * .0012f, y); for (int j = 0; j < 7; j++) { float a0 = j / 7f * 6.283f + i, a1 = (j + 1) / 7f * 6.283f + i; z.Uc(o, o + new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0)) * c, o + new Vector3(Mathf.Cos(a1), 0f, Mathf.Sin(a1)) * c, k); }
                }
                if (su)
                {
                    float sag = sehir ? 14.6f : 10.6f; const int NX = 16; int nz = 8; float X(float zz) => Mathf.Min(20.95f, 42.9f - zz); Color Su(float d) => Color.Lerp(new Color(.05f, .52f, .56f), new Color(.005f, .28f, .42f), Mathf.Clamp01(d + F(-.18f, .18f)));
                    var g = new Vector3[NX + 1, nz + 1]; for (int j = 0; j <= nz; j++) for (int i = 0; i <= NX; i++) { float zz = Mathf.Lerp(sag - 3f, 24.8f, j / (float)nz) + (j > 0 && j < nz ? F(-.5f, .5f) : 0f); g[i, j] = V(Mathf.Lerp(-X(zz), X(zz), i / (float)NX) + (i > 0 && i < NX ? F(-.6f, .6f) : 0f), -1.06f + (i > 0 && i < NX && j < nz ? F(-.05f, .14f) : 0f), zz); }
                    for (int j = 0; j < nz; j++) for (int i = 0; i < NX; i++) { z.Uc(g[i, j], g[i + 1, j], g[i, j + 1], Su(j / (float)nz)); z.Uc(g[i + 1, j], g[i + 1, j + 1], g[i, j + 1], Su(j / (float)nz)); }
                    for (int i = 0; i < NX; i++) Duvar(g[i, nz], g[i + 1, nz], -1.6f, -1.0f, new Color(.01f, .24f, .34f)); for (int j = 0; j < nz; j++) { Duvar(g[0, j], g[0, j + 1], -1.6f, -1.0f, new Color(.01f, .24f, .34f)); Duvar(g[NX, j], g[NX, j + 1], -1.6f, -1.0f, new Color(.01f, .24f, .34f)); }
                    if (sehir) for (int i = 0; i < NX; i++) { float x0 = Mathf.Lerp(-20.95f, 20.95f, i / (float)NX), x1 = Mathf.Lerp(-20.95f, 20.95f, (i + 1) / (float)NX); float K(float x) => 15.4f + 1.1f * Mathf.Sin(x * .23f + .6f) + .5f * Mathf.Sin(x * .61f); void Kum(float o, float y, Color c) => z.Dort(V(x0, y, 10f), V(x1, y, 10f), V(x0, y - .14f, K(x0) + o), V(x1, y - .14f, K(x1) + o), c); Kum(1.3f, -.86f, new Color(.62f, .84f, .80f)); Kum(.5f, -.80f, new Color(.90f, .89f, .80f)); Kum(-.1f, -.60f, new Color(.66f, .47f, .22f)); Kum(-1.9f, -.34f, new Color(.75f, .58f, .32f)); }
                }
                // yol: dünyanın kendi yüzeyi
                const float RZ = 4.5f, RW = 4.3f; var yan2 = yuz.Ham ? yuz.Yan(b) : new Color(.80f, .77f, .70f); z.Dort(V(-20.9f, .07f, RZ - 5f), V(20.9f, .07f, RZ - 5f), V(-20.9f, .07f, RZ + 5f), V(20.9f, .07f, RZ + 5f), yan2); foreach (float w in new[] { -5f, 5f }) z.Dort(V(-20.9f, .07f, RZ + w), V(20.9f, .07f, RZ + w), V(-20.9f, -.02f, RZ + w), V(20.9f, -.02f, RZ + w), yan2 * .8f, 0, w < 0f);
                if (!yuz.Ham) for (int i = -4; i < 5; i++) z.Dort(V(i * 4.6f - 1.1f, .135f, RZ - .14f), V(i * 4.6f + 1.1f, .135f, RZ - .14f), V(i * 4.6f - 1.1f, .135f, RZ + .14f), V(i * 4.6f + 1.1f, .135f, RZ + .14f), new Color(.86f, .86f, .84f));
                var ym = new Mesh { name = "Yol" }; ym.vertices = new[] { V(-20.95f, .11f, RZ + RW), V(-20.95f, .11f, RZ - RW), V(20.95f, .11f, RZ + RW), V(20.95f, .11f, RZ - RW) }; ym.normals = new[] { Vector3.up, Vector3.up, Vector3.up, Vector3.up }; ym.SetUVs(0, new List<Vector4> { new Vector4(RW, 0f, 0f, RW), new Vector4(-RW, 0f, 0f, RW), new Vector4(RW, 41.9f, 0f, RW), new Vector4(-RW, 41.9f, 0f, RW) }); ym.triangles = new[] { 0, 1, 2, 2, 1, 3 };
                var my = Mal("DunyaYol"); yuz.Ayarla(my, b, ad); var oa = my.GetVector("_Ort"); oa.w *= .5f; my.SetVector("_Ort", oa); Ciz(kok, ym, my, false);
                var mz = Mal("DunyaNesne"); mz.EnableKeyword("_ZEMIN"); var zm = z.Bitir("Zemin"); Ciz(kok, zm, mz, true); var mn = Mal("DunyaNesne");
                void Koy(string isim, int id, float x, float y, float zz, float olcek, Vector3 kutu, bool agac)
                {
                    if (id < 0 && !no.TryGetValue(isim, out id)) { eksik += isim + " "; return; }
                    var m = P.Model(id); float q2 = olcek > 0f ? olcek : Mathf.Min(kutu.x / m.Boyut.x, kutu.y / m.Boyut.y, kutu.z / m.Boyut.z); on.TryGetValue(id, out float o); var g = new GameObject(m.Ad).transform; g.SetParent(kok, false); g.localPosition = V(x, y, zz); g.localRotation = Quaternion.Euler(0f, agac ? F(0f, 360f) : 180f - o, 0f); g.localScale = Vector3.one * q2;
                    foreach (var pr in m.Parcalar) { var c = Ciz(g, pr.Mesh, mn, true); c.localPosition = pr.Pivot; }
                }
                if (sehir) foreach (var l in AdaSehir.Split(';')) { var c = l.Split(' '); float S(int i) => float.Parse(c[i], CultureInfo.InvariantCulture); Koy(c[0], -1, S(1), S(4), S(2), S(3), default, c[0].StartsWith("tree") || c[0].StartsWith("palm")); }
                else
                {
                    Koy(t[0], -1, 0f, .02f, -16.2f, 0f, new Vector3(40.6f, 26f, 17f), false); var ev = t[1].Split(' '); for (int i = 0; i < 3; i++) Koy(ev[i], -1, new[] { -13.6f, 0f, 13.4f }[i], .02f, -5.2f, 0f, new Vector3(11.6f, 11.5f, 8.2f), false);
                    var ag = t[2].Length > 0 ? t[2].Split(' ') : new string[0]; var es = kucuk.Where(i => !ev.Contains(P.ModelAdi(i).Substring(P.ModelAdi(i).LastIndexOf('/') + 1))).Take(3).ToArray(); if (t[3].Length > 0) es = t[3].Split(' ').Where(no.ContainsKey).Select(x => no[x]).ToArray();
                    if (!su)
                    {
                        float[] ax = { -17.4f, -13.6f, -4.4f, 7.6f, 17.2f, 13.4f }, az = { 13.4f, 21f, 22f, 20.8f, 13.6f, 20f }; for (int i = 0; i < 6 && ag.Length > 0; i++) Koy(ag[i % ag.Length], -1, ax[i], 0f, az[i], 0f, new Vector3(5.6f, 7.2f + i % 3 * .8f, 9f), true);
                        for (int i = 0; i < es.Length; i++) Koy("", es[i], new[] { -9.6f, 3.4f, 11.4f }[i], 0f, new[] { 17.6f, 17.4f, 15.4f }[i], 0f, new Vector3(6.4f, 5.2f, 5f), false);
                    }
                    else
                    {
                        for (int i = 0; i < 4 && ag.Length > 0; i++) Koy(ag[i % ag.Length], -1, new[] { -18.4f, -6.7f, 6.8f, 18.6f }[i], 0f, -1.6f, 0f, new Vector3(4.2f, 7f, 5f), true);
                        var dz = no.Keys.Where(x => new[] { "yelkenli", "surat_teknesi", "motoryat", "romorkor", "balikci", "feribot", "kilavuz" }.Any(x.Contains) && !x.Contains("yaris")).Take(4).ToArray(); for (int i = 0; i < dz.Length; i++) Koy(dz[i], -1, new[] { -13f, -2.4f, 8.6f, 15.4f }[i], -1f, new[] { 17f, 20f, 16.4f, 21f }[i], 0f, new Vector3(8f, 8f, 9f), false);
                    }
                }
                foreach (var c in new[] { new Vector3(0, -5.4f, 6.5f), new Vector3(1, 6.4f, 2.6f) })
                { var g = new GameObject("Araba").transform; g.SetParent(kok, false); g.localPosition = V(c.y, .12f, c.z); g.localRotation = Quaternion.Euler(0f, 90f, 0f); g.localScale = Vector3.one * DunyaAraba.Olcek * 1.65f; var a = DunyaAraba.Vitrin(g, P, (int)c.x, 0f); a.TekerDondur(.4f); a.Goster(0f, .6f); }
                kok.SetPositionAndRotation(new Vector3(0f, -3f, 0f), Quaternion.Euler(0f, 28.65f, 0f)); kok.localScale = Vector3.one * .46f;
                b.Gunes = new Vector3(-.60f, .74f, -.50f).normalized; b.GunesSiddeti = Mathf.Max(b.GunesSiddeti, 1f); b.GunesYuksekligi = Mathf.Max(b.GunesYuksekligi, .5f); b.SisYogunlugu = 0f; b.Islak = false;
                using (var isik = new DunyaIsigi(b, false, 512))
                {
                    q.Gunes.transform.rotation = Quaternion.LookRotation(-b.Gunes); var k = q.Kam; k.fieldOfView = 26f; k.aspect = 1f; k.nearClipPlane = 5f; k.farClipPlane = 300f; k.cullingMask = ~0; k.layerCullDistances = new float[32]; k.clearFlags = CameraClearFlags.SolidColor; k.transform.position = new Vector3(6.4f, 28.6f, -61.5f); k.transform.rotation = Quaternion.LookRotation(new Vector3(0f, 1.2f, 0f) - k.transform.position);
                    var u = (UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline; float uz = u.shadowDistance; int kas = u.shadowCascadeCount; u.shadowDistance = 120f; u.shadowCascadeCount = 1;
                    try { k.backgroundColor = Color.black; Yaz(k, 1200, 1200, $"Logs/ada/{ad}_s.jpg", 100); k.backgroundColor = Color.white; Yaz(k, 1200, 1200, $"Logs/ada/{ad}_b.jpg", 100); } finally { u.shadowDistance = uz; u.shadowCascadeCount = kas; }
                }
                Object.DestroyImmediate(kok.gameObject); foreach (var m in new Object[] { zm, ym, mz, my, mn }) Object.DestroyImmediate(m); return $"{ad} {(eksik.Length > 0 ? "eksik: " + eksik : "ok")}";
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
                    var yz = DunyaYol.Al(q.Paket.Anahtar); var yr = yz.Orta(b) * F(.97f, 1.04f); Serit(-50f, 50f, .08f, Color.Lerp(b.Zemin1, yr, .45f));
                    if (yz.Ham) { Serit(-41f, 41f, .10f, yz.Yan(b)); Serit(-36f, 36f, .12f, yr); foreach (float w in new[] { -13f, 13f }) Serit(w - 4f, w + 4f, .14f, Color.Lerp(yr, yz.Iz.linear, .8f)); }
                    else { Serit(-41f, 41f, .10f, b.Kenar * .9f); Serit(-36f, 36f, .12f, yr); if (i % 4 < 2) Serit(-1.8f, 1.8f, .14f, b.Kenar * .95f); }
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
