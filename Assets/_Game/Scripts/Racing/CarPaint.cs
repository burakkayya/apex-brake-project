using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Palet dokulu low poly araçları boyar: dokunun boya tohumu noktasından başlayıp komşusuna benzeyen piksellere yayılan
    /// bölge (gövde rengi hücresi; renk geçişli hücrelerde tüm geçiş) hedef renge çevrilir, parlaklık farkları korunur.
    /// Her (doku, tohum, renk) için bir kez üretilir ve paylaşılır. Doku okunabilir değilse boya uygulanmaz.
    /// </summary>
    public static class CarPaint
    {
        static readonly Dictionary<(Texture2D, int, int, Color32), Texture2D> TexCache = new Dictionary<(Texture2D, int, int, Color32), Texture2D>();
        static readonly Dictionary<(Material, Texture2D), Material> MatCache = new Dictionary<(Material, Texture2D), Material>();

        /// <summary>Komşu pikseller arası en büyük renk farkı (0..255, kanal başına); geçişleri izler, hücre sınırında durur.</summary>
        public const int NeighbourTolerance = 10;

        public static void Apply(GameObject skin, Vector2 seedUv, Color color)
        {
            foreach (var r in skin.GetComponentsInChildren<Renderer>(true))
            {
                var mats = r.sharedMaterials;
                bool changed = false;
                for (int i = 0; i < mats.Length; i++)
                {
                    var m = mats[i];
                    if (m == null || !m.HasProperty("_BaseMap")) continue;
                    if (!(m.GetTexture("_BaseMap") is Texture2D src)) continue;
                    var tex = Recolor(src, seedUv, color);
                    if (tex == null) continue;
                    var key = (m, tex);
                    if (!MatCache.TryGetValue(key, out var inst) || inst == null)
                    {
                        inst = new Material(m) { name = m.name + "_Paint" };
                        inst.SetTexture("_BaseMap", tex);
                        if (inst.HasProperty("_MainTex")) inst.SetTexture("_MainTex", tex);
                        MatCache[key] = inst;
                    }
                    mats[i] = inst;
                    changed = true;
                }
                if (changed) r.sharedMaterials = mats;
            }
        }

        public static Texture2D Recolor(Texture2D src, Vector2 seedUv, Color color)
        {
            if (src == null || !src.isReadable) return null;
            int w = src.width, h = src.height;
            int sx = Mathf.Clamp(Mathf.FloorToInt(seedUv.x * w), 0, w - 1);
            int sy = Mathf.Clamp(Mathf.FloorToInt(seedUv.y * h), 0, h - 1);
            Color32 c32 = color;
            var key = (src, sx, sy, c32);
            if (TexCache.TryGetValue(key, out var cached) && cached != null) return cached;

            var px = src.GetPixels32();
            var region = Region(px, w, h, sx, sy, NeighbourTolerance);
            var seed = px[sy * w + sx];
            float seedLum = Mathf.Max(Lum(seed), 0.04f);
            foreach (int i in region)
            {
                float k = Mathf.Clamp(Lum(px[i]) / seedLum, 0.4f, 1.6f);
                px[i] = new Color32((byte)Mathf.Clamp(c32.r * k, 0, 255), (byte)Mathf.Clamp(c32.g * k, 0, 255),
                    (byte)Mathf.Clamp(c32.b * k, 0, 255), px[i].a);
            }
            var tex = new Texture2D(w, h, TextureFormat.RGBA32, true)
            {
                name = src.name + "_Paint", filterMode = src.filterMode, wrapMode = src.wrapMode, anisoLevel = src.anisoLevel,
            };
            tex.SetPixels32(px);
            tex.Apply(true, false);
            TexCache[key] = tex;
            return tex;
        }

        /// <summary>Tohumdan 4 komşuluk ile yayılan, komşusuna <paramref name="tol"/> içinde benzeyen piksellerin dizinleri.</summary>
        public static List<int> Region(Color32[] px, int w, int h, int sx, int sy, int tol)
        {
            var result = new List<int>();
            var seen = new bool[px.Length];
            var stack = new Stack<int>();
            int s = sy * w + sx;
            stack.Push(s); seen[s] = true;
            while (stack.Count > 0)
            {
                int i = stack.Pop();
                result.Add(i);
                int x = i % w, y = i / w;
                Try(x + 1, y, i); Try(x - 1, y, i); Try(x, y + 1, i); Try(x, y - 1, i);
            }
            return result;

            void Try(int x, int y, int from)
            {
                if (x < 0 || y < 0 || x >= w || y >= h) return;
                int j = y * w + x;
                if (seen[j] || !Near(px[j], px[from], tol)) return;
                seen[j] = true;
                stack.Push(j);
            }
        }

        static bool Near(Color32 a, Color32 b, int tol) =>
            Mathf.Abs(a.r - b.r) <= tol && Mathf.Abs(a.g - b.g) <= tol && Mathf.Abs(a.b - b.b) <= tol;

        static float Lum(Color32 c) => (0.299f * c.r + 0.587f * c.g + 0.114f * c.b) / 255f;
    }
}
