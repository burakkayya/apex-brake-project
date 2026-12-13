using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ApexBrake.UIKit
{
    /// <summary>
    /// Vektör arayüz şekli (doku gerektirmez, her çözünürlükte keskin): yuvarlak köşeli ya da eğik (paralelkenar) dikdörtgen,
    /// dikey/yatay renk geçişi, kenar çizgisi, yumuşak kenar (kenar yumuşatma) ve altta yumuşak gölge. Graphic.color çarpandır.
    /// Fill (0..1) şekli soldan sağa kırpar (ilerleme çubukları).
    /// </summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class UiShape : MaskableGraphic
    {
        [SerializeField] float _radius = 24f;
        [SerializeField] float _skew;                       // üst kenarın alt kenara göre yatay kayması (px; + sağa)
        [SerializeField] Color _top = Color.white, _bottom = Color.white;
        [SerializeField] bool _horizontal;                  // renk geçişi soldan (top) sağa (bottom)
        [SerializeField] float _outline;
        [SerializeField] Color _outlineColor = new Color(1f, 1f, 1f, 0.25f);
        [SerializeField] float _feather = 1.2f;
        [SerializeField] float _shadow;
        [SerializeField] Vector2 _shadowOffset = new Vector2(0f, -10f);
        [SerializeField] Color _shadowColor = new Color(0f, 0f, 0.05f, 0.5f);
        [SerializeField] float _fill = 1f;
        [SerializeField] float _gloss;                      // üst yarıya beyaz parlama (0..1)

        const int Seg = 6;

        public float Radius { get => _radius; set { _radius = value; SetVerticesDirty(); } }
        public float Skew { get => _skew; set { _skew = value; SetVerticesDirty(); } }
        public float Outline { get => _outline; set { _outline = value; SetVerticesDirty(); } }
        public Color OutlineColor { get => _outlineColor; set { _outlineColor = value; SetVerticesDirty(); } }
        public float Feather { get => _feather; set { _feather = value; SetVerticesDirty(); } }
        public float Fill { get => _fill; set { value = Mathf.Clamp01(value); if (Mathf.Approximately(value, _fill)) return; _fill = value; SetVerticesDirty(); } }
        public float Gloss { get => _gloss; set { _gloss = value; SetVerticesDirty(); } }
        public bool Horizontal { get => _horizontal; set { _horizontal = value; SetVerticesDirty(); } }

        public void SetGradient(Color top, Color bottom) { _top = top; _bottom = bottom; SetVerticesDirty(); }
        public void SetSolid(Color c) => SetGradient(c, c);
        public Color Top => _top;
        public Color Bottom => _bottom;

        public void SetShadow(float size, Vector2 offset, Color c) { _shadow = size; _shadowOffset = offset; _shadowColor = c; SetVerticesDirty(); }

        readonly List<Vector2> _a = new List<Vector2>(32), _b = new List<Vector2>(32);

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            Rect r = GetPixelAdjustedRect();
            if (_fill < 1f) r.width *= Mathf.Max(0f, _fill);
            if (r.width <= 0.5f || r.height <= 0.5f) return;
            Rect full = GetPixelAdjustedRect();

            if (_shadow > 0f && _shadowColor.a > 0f)
            {
                var sr = r; sr.position += _shadowOffset;
                Color sc = _shadowColor; sc.a *= color.a;
                Poly(sr, 0f, _a); Fan(vh, _a, sc, sc, false, full);
                Poly(sr, _shadow, _b); Strip(vh, _a, _b, sc, sc.WithA(0f));
            }

            float inset = _outline > 0f ? _outline : 0f;
            Poly(r, -inset, _a);
            FanGradient(vh, _a, full);
            if (_gloss > 0f) DrawGloss(vh, r, inset);
            Color edge = _outline > 0f ? _outlineColor * color : Grad(r.yMax, r.xMin, full);
            if (_outline > 0f)
            {
                Poly(r, 0f, _b);
                Strip(vh, _a, _b, edge, edge);
                _a.Clear(); _a.AddRange(_b);
                if (_feather > 0f) { Poly(r, _feather, _b); Strip(vh, _a, _b, edge, edge.WithA(0f)); }
            }
            else if (_feather > 0f)
            {
                Poly(r, _feather, _b);
                StripGradient(vh, _a, _b, full);
            }
        }

        void DrawGloss(VertexHelper vh, Rect r, float inset)
        {
            var g = r; g.yMin = r.center.y; g.xMin += inset; g.xMax -= inset; g.yMax -= inset;
            var tmp = new List<Vector2>(32);
            Poly(g, 0f, tmp, Mathf.Max(0f, _radius - inset), true);
            Color top = new Color(1f, 1f, 1f, 0.22f * _gloss * color.a), bottom = new Color(1f, 1f, 1f, 0f);
            int start = vh.currentVertCount;
            Vector2 c = Vector2.zero; foreach (var p in tmp) c += p; c /= tmp.Count;
            vh.AddVert(c, Color.Lerp(bottom, top, 0.5f), Vector4.zero);
            foreach (var p in tmp)
            {
                float t = Mathf.InverseLerp(g.yMin, g.yMax, p.y);
                vh.AddVert(p, Color.Lerp(bottom, top, t), Vector4.zero);
            }
            for (int i = 0; i < tmp.Count; i++) vh.AddTriangle(start, start + 1 + i, start + 1 + (i + 1) % tmp.Count);
        }

        Color Grad(float y, float x, Rect full)
        {
            float t = _horizontal ? Mathf.InverseLerp(full.xMin, full.xMax, x) : Mathf.InverseLerp(full.yMin, full.yMax, y);
            return (_horizontal ? Color.Lerp(_top, _bottom, t) : Color.Lerp(_bottom, _top, t)) * color;
        }

        void FanGradient(VertexHelper vh, List<Vector2> pts, Rect full)
        {
            int start = vh.currentVertCount;
            Vector2 c = Vector2.zero; foreach (var p in pts) c += p; c /= pts.Count;
            vh.AddVert(c, Grad(c.y, c.x, full), Vector4.zero);
            foreach (var p in pts) vh.AddVert(p, Grad(p.y, p.x, full), Vector4.zero);
            for (int i = 0; i < pts.Count; i++) vh.AddTriangle(start, start + 1 + i, start + 1 + (i + 1) % pts.Count);
        }

        static void Fan(VertexHelper vh, List<Vector2> pts, Color a, Color b, bool grad, Rect full)
        {
            int start = vh.currentVertCount;
            Vector2 c = Vector2.zero; foreach (var p in pts) c += p; c /= pts.Count;
            vh.AddVert(c, a, Vector4.zero);
            foreach (var p in pts) vh.AddVert(p, b, Vector4.zero);
            for (int i = 0; i < pts.Count; i++) vh.AddTriangle(start, start + 1 + i, start + 1 + (i + 1) % pts.Count);
        }

        static void Strip(VertexHelper vh, List<Vector2> inner, List<Vector2> outer, Color ci, Color co)
        {
            int n = inner.Count, start = vh.currentVertCount;
            for (int i = 0; i < n; i++) { vh.AddVert(inner[i], ci, Vector4.zero); vh.AddVert(outer[i], co, Vector4.zero); }
            for (int i = 0; i < n; i++)
            {
                int j = (i + 1) % n;
                int a = start + 2 * i, b = a + 1, c = start + 2 * j, d = c + 1;
                vh.AddTriangle(a, b, d); vh.AddTriangle(a, d, c);
            }
        }

        void StripGradient(VertexHelper vh, List<Vector2> inner, List<Vector2> outer, Rect full)
        {
            int n = inner.Count, start = vh.currentVertCount;
            for (int i = 0; i < n; i++)
            {
                var ci = Grad(inner[i].y, inner[i].x, full);
                vh.AddVert(inner[i], ci, Vector4.zero); vh.AddVert(outer[i], ci.WithA(0f), Vector4.zero);
            }
            for (int i = 0; i < n; i++)
            {
                int j = (i + 1) % n;
                int a = start + 2 * i, b = a + 1, c = start + 2 * j, d = c + 1;
                vh.AddTriangle(a, b, d); vh.AddTriangle(a, d, c);
            }
        }

        void Poly(Rect r, float grow, List<Vector2> pts) => Poly(r, grow, pts, -1f, false);

        /// <summary>Yuvarlak köşeli dikdörtgenin çevresi (saat yönünün tersine), grow kadar büyütülmüş, eğim uygulanmış.</summary>
        void Poly(Rect r, float grow, List<Vector2> pts, float radiusOverride, bool squareBottom)
        {
            pts.Clear();
            float rad = radiusOverride >= 0f ? radiusOverride : _radius;
            rad = Mathf.Min(rad, Mathf.Min(r.width, r.height) * 0.5f);
            float rr = Mathf.Max(0f, rad + grow);
            float xMin = r.xMin - grow, xMax = r.xMax + grow, yMin = r.yMin - grow, yMax = r.yMax + grow;
            float bl = squareBottom ? 0f : rr;
            Corner(pts, xMax - rr, yMax - rr, rr, 0f);          // sağ üst
            Corner(pts, xMin + rr, yMax - rr, rr, 90f);         // sol üst
            Corner(pts, xMin + bl, yMin + bl, bl, 180f);        // sol alt
            Corner(pts, xMax - bl, yMin + bl, bl, 270f);        // sağ alt
            if (Mathf.Abs(_skew) > 0.01f)
            {
                float cy = r.center.y, h = Mathf.Max(1f, r.height);
                for (int i = 0; i < pts.Count; i++) { var p = pts[i]; p.x += (p.y - cy) / h * _skew; pts[i] = p; }
            }
        }

        static void Corner(List<Vector2> pts, float cx, float cy, float rad, float startDeg)
        {
            for (int i = 0; i <= Seg; i++)
            {
                float a = (startDeg + 90f * i / Seg) * Mathf.Deg2Rad;
                pts.Add(new Vector2(cx + Mathf.Cos(a) * rad, cy + Mathf.Sin(a) * rad));
            }
        }
    }
}
