using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ApexBrake.UIKit
{
    /// <summary>Kalıp tonları (üst pah, yüz, alt pah, yan kenar, yazı).</summary>
    public enum Ton { Sari, Mavi, Kirmizi, Yesil, Koyu, Buz, Panel, Pasif, SariSatir, BuzSatir }

    /// <summary>
    /// Modellerle aynı dilde arayüz kalıbı: köşeleri 45° kesik, üstü ışıklı altı gölgeli düz renkli yüz; Dudak &gt; 0 ise altta kalın koyu kenar
    /// (düğme). Doku kullanmaz, her çözünürlükte keskindir.
    /// </summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class UiKalip : MaskableGraphic
    {
        [SerializeField] Ton _ton = Ton.Buz;
        [SerializeField] float _kesik = 33f, _dudak, _pah = 11f;

        public Ton Ton { get => _ton; set { if (_ton == value) return; _ton = value; SetVerticesDirty(); } }
        public float Kesik { get => _kesik; set { _kesik = value; SetVerticesDirty(); } }
        public float Dudak { get => _dudak; set { _dudak = value; SetVerticesDirty(); } }
        public float Pah { get => _pah; set { _pah = value; SetVerticesDirty(); } }

        // ton: üst pah, yüz, alt pah, yan kenar, yazı
        static readonly Color[][] T =
        {
            R(0xFFE384, 0xFFC41F, 0xF2A900, 0xB47400, 0x18203F), R(0x5FA6F5, 0x1F74D6, 0x195FB4, 0x123F7C, 0xFFFFFF), R(0xFF8F7D, 0xE23A2A, 0xC22C1F, 0x861A11, 0xFFFFFF),
            R(0x8CEBB2, 0x3FC477, 0x2CA55F, 0x176A3B, 0x18203F), R(0x46568C, 0x25305C, 0x1B2448, 0x10162F, 0xFFFFFF), R(0xFFFFFF, 0xF1F5FB, 0xD5DEED, 0x9FAEC8, 0x18203F),
            R(0xFFFFFF, 0xF1F5FB, 0xC9D4E6, 0x8FA0BF, 0x18203F), R(0xD3DCE9, 0xC3CEE0, 0xB3C0D6, 0x8FA0BF, 0x56638C), R(0xFFE384, 0xFFC41F, 0xF2A900, 0xB47400, 0x18203F), R(0xFFFFFF, 0xF1F5FB, 0xD5DEED, 0x9FAEC8, 0x18203F),
        };
        static Color[] R(params int[] h) { var c = new Color[h.Length]; for (int i = 0; i < h.Length; i++) c[i] = Theme.Hex(h[i]); return c; }
        public static Color Renk(Ton t, int i) => T[(int)t][i];
        public static Color Yazi(Ton t) => T[(int)t][4];

        readonly List<Vector2> _p = new List<Vector2>(16), _q = new List<Vector2>(16), _r = new List<Vector2>(16);

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            var r = GetPixelAdjustedRect(); if (r.width < 1f || r.height < 1f) return;
            var c = T[(int)_ton]; float pah = Mathf.Min(_pah, r.height * .22f);
            if (_dudak > 0f) { Sekizgen(r, _kesik, 0f, _p); Yelpaze(vh, _p, c[3] * color); Yumusat(vh, r, y => c[3] * color); }
            var f = r; f.yMin += _dudak; Sekizgen(f, _kesik, 0f, _p);
            float y0 = f.yMin, y1 = f.yMin + pah, y2 = f.yMax - pah, y3 = f.yMax;
            Dilim(vh, y0, y1, c[2] * color); Dilim(vh, y1, y2, c[1] * color); Dilim(vh, y2, y3, c[0] * color);
            Yumusat(vh, f, y => (y < y1 ? c[2] : y > y2 ? c[0] : c[1]) * color);
        }

        void Sekizgen(Rect r, float k, float buyut, List<Vector2> o)
        {
            k = Mathf.Min(k, Mathf.Min(r.width, r.height) * .5f); float x0 = r.xMin - buyut, x1 = r.xMax + buyut, y0 = r.yMin - buyut, y1 = r.yMax + buyut; k += buyut * .586f;
            o.Clear(); o.Add(new Vector2(x0 + k, y1)); o.Add(new Vector2(x1 - k, y1)); o.Add(new Vector2(x1, y1 - k)); o.Add(new Vector2(x1, y0 + k)); o.Add(new Vector2(x1 - k, y0)); o.Add(new Vector2(x0 + k, y0)); o.Add(new Vector2(x0, y0 + k)); o.Add(new Vector2(x0, y1 - k));
        }

        // _p çokgeninin [a, b] yükseklik dilimi
        void Dilim(VertexHelper vh, float a, float b, Color c)
        {
            Kes(_p, _q, a, 1f); Kes(_q, _r, b, -1f); Yelpaze(vh, _r, c);
        }

        static void Kes(List<Vector2> i, List<Vector2> o, float y, float yon)
        {
            o.Clear();
            for (int k = 0; k < i.Count; k++)
            {
                var a = i[k]; var b = i[(k + 1) % i.Count]; float da = (a.y - y) * yon, db = (b.y - y) * yon;
                if (da >= 0f) o.Add(a);
                if (da * db < 0f) o.Add(Vector2.Lerp(a, b, da / (da - db)));
            }
        }

        static void Yelpaze(VertexHelper vh, List<Vector2> p, Color c)
        {
            if (p.Count < 3) return; int s = vh.currentVertCount;
            foreach (var v in p) vh.AddVert(v, c, Vector4.zero);
            for (int i = 1; i < p.Count - 1; i++) vh.AddTriangle(s, s + i, s + i + 1);
        }

        void Yumusat(VertexHelper vh, Rect r, System.Func<float, Color> renk)
        {
            Sekizgen(r, _kesik, 0f, _q); Sekizgen(r, _kesik, 1.2f, _r); int n = _q.Count, s = vh.currentVertCount;
            for (int i = 0; i < n; i++) { var c = renk(_q[i].y); vh.AddVert(_q[i], c, Vector4.zero); c.a = 0f; vh.AddVert(_r[i], c, Vector4.zero); }
            for (int i = 0; i < n; i++) { int a = s + 2 * i, b = s + 2 * ((i + 1) % n); vh.AddTriangle(a, a + 1, b + 1); vh.AddTriangle(a, b + 1, b); }
        }
    }

    /// <summary>Altıgen taş (sıra, bölüm numarası): altı pahlı dış yüz, düz iç yüz.</summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class UiTas : MaskableGraphic
    {
        [SerializeField] Ton _ton = Ton.Sari; [SerializeField] bool _duz;
        public Ton Ton { get => _ton; set { if (_ton == value) return; _ton = value; SetVerticesDirty(); } }
        /// <summary>Yalnız düz renkli dış altıgen (halka canlandırması).</summary>
        public bool Duz { get => _duz; set { _duz = value; SetVerticesDirty(); } }

        static readonly Vector2[] D = { new Vector2(50, 1), new Vector2(93, 25.5f), new Vector2(93, 74.5f), new Vector2(50, 99), new Vector2(7, 74.5f), new Vector2(7, 25.5f) };
        static readonly Vector2[] I = { new Vector2(50, 12), new Vector2(83, 31), new Vector2(83, 69), new Vector2(50, 88), new Vector2(17, 69), new Vector2(17, 31) };
        static readonly int[] K = { 0, 2, 3, 3, 2, 0 };

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); var r = GetPixelAdjustedRect(); float o = Mathf.Min(r.width, r.height) / 100f; var m = r.center;
            Vector2 P(Vector2 v, float b = 1f) => m + new Vector2(v.x - 50f, 50f - v.y) * (o * b);
            float bu = 1f + 1.4f / Mathf.Max(1f, o * 50f);
            for (int i = 0; i < 6; i++)
            {
                int j = (i + 1) % 6; var c = UiKalip.Renk(_ton, _duz ? 1 : K[i]) * color; int s = vh.currentVertCount;
                vh.AddVert(P(D[i]), c, Vector4.zero); vh.AddVert(P(D[j]), c, Vector4.zero); vh.AddVert(P(I[j]), c, Vector4.zero); vh.AddVert(P(I[i]), c, Vector4.zero);
                var c0 = c; c0.a = 0f; vh.AddVert(P(D[i], bu), c0, Vector4.zero); vh.AddVert(P(D[j], bu), c0, Vector4.zero);
                vh.AddTriangle(s, s + 1, s + 2); vh.AddTriangle(s, s + 2, s + 3); vh.AddTriangle(s + 4, s + 5, s + 1); vh.AddTriangle(s + 4, s + 1, s);
            }
            var ic = UiKalip.Renk(_ton, 1) * color; int q = vh.currentVertCount;
            for (int i = 0; i < 6; i++) vh.AddVert(P(I[i]), ic, Vector4.zero);
            for (int i = 1; i < 5; i++) vh.AddTriangle(q, q + i, q + i + 1);
        }
    }

    /// <summary>Alanı kaplayan resim: oranı korunur, taşan kısmı kesilir; Kesik &gt; 0 ise köşeleri 45° kesiktir.</summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class UiFoto : MaskableGraphic
    {
        Texture2D _doku; float _kesik, _odak = .5f;
        public Texture2D Doku { get => _doku; set { _doku = value; enabled = value != null; SetAllDirty(); } }
        public float Kesik { get => _kesik; set { _kesik = value; SetVerticesDirty(); } }
        /// <summary>Yandan kesilince resmin hangi kısmı kalsın (0 sol, 1 sağ).</summary>
        public float Odak { get => _odak; set { _odak = value; SetVerticesDirty(); } }
        public override Texture mainTexture => _doku != null ? _doku : s_WhiteTexture;

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); var r = GetPixelAdjustedRect(); if (_doku == null || r.width < 1f || r.height < 1f) return;
            float o = r.width / r.height, t = _doku.width / (float)_doku.height; var u = o < t ? new Rect((1f - o / t) * _odak, 0f, o / t, 1f) : new Rect(0f, (1f - t / o) * .5f, 1f, t / o); float k = Mathf.Min(_kesik, Mathf.Min(r.width, r.height) * .5f);
            void V(float x, float y) => vh.AddVert(new Vector3(r.xMin + x, r.yMin + y), color, new Vector2(u.x + u.width * x / r.width, u.y + u.height * y / r.height));
            if (k <= 0f) { V(0, 0); V(0, r.height); V(r.width, r.height); V(r.width, 0); vh.AddTriangle(0, 1, 2); vh.AddTriangle(0, 2, 3); return; }
            V(k, 0); V(0, k); V(0, r.height - k); V(k, r.height); V(r.width - k, r.height); V(r.width, r.height - k); V(r.width, k); V(r.width - k, 0); for (int i = 1; i < 7; i++) vh.AddTriangle(0, i, i + 1);
        }
    }
}
