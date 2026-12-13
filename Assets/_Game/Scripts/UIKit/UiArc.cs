using UnityEngine;
using UnityEngine.UI;

namespace ApexBrake.UIKit
{
    /// <summary>Halka yayı (hız göstergesi, dairesel ilerleme): başlangıç/bitiş açısı, kalınlık, doluluk ve yay boyunca renk geçişi.</summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class UiArc : MaskableGraphic
    {
        [SerializeField] float _startDeg = 225f, _endDeg = -45f;   // saat yönünde: 225° (sol alt) → −45° (sağ alt)
        [SerializeField] float _thickness = 18f;
        [SerializeField] float _fill = 1f;
        [SerializeField] Color _from = Color.white, _to = Color.white;
        [SerializeField] int _segments = 48;
        [SerializeField] float _feather = 1.2f;

        public float Fill { get => _fill; set { value = Mathf.Clamp01(value); if (Mathf.Abs(value - _fill) < 0.002f) return; _fill = value; SetVerticesDirty(); } }
        public float Thickness { get => _thickness; set { _thickness = value; SetVerticesDirty(); } }
        public void SetAngles(float start, float end) { _startDeg = start; _endDeg = end; SetVerticesDirty(); }
        public void SetGradient(Color from, Color to) { _from = from; _to = to; SetVerticesDirty(); }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            if (_fill <= 0.001f) return;
            Rect r = GetPixelAdjustedRect();
            float outer = Mathf.Min(r.width, r.height) * 0.5f, inner = Mathf.Max(0f, outer - _thickness);
            Vector2 c = r.center;
            int n = Mathf.Max(2, Mathf.CeilToInt(_segments * _fill));
            float sweep = (_endDeg - _startDeg) * _fill;
            for (int i = 0; i <= n; i++)
            {
                float t = (float)i / n;
                float a = (_startDeg + sweep * t) * Mathf.Deg2Rad;
                var dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                var col = Color.Lerp(_from, _to, t * _fill) * color;
                var clear = col; clear.a = 0f;
                vh.AddVert(c + dir * (inner - _feather), clear, Vector4.zero);
                vh.AddVert(c + dir * inner, col, Vector4.zero);
                vh.AddVert(c + dir * outer, col, Vector4.zero);
                vh.AddVert(c + dir * (outer + _feather), clear, Vector4.zero);
                if (i == 0) continue;
                int b = (i - 1) * 4, k = i * 4;
                for (int s = 0; s < 3; s++)
                {
                    vh.AddTriangle(b + s, b + s + 1, k + s + 1);
                    vh.AddTriangle(b + s, k + s + 1, k + s);
                }
            }
        }
    }
}
