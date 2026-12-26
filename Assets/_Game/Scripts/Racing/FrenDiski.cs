using UnityEngine;
using UnityEngine.UI;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Küçük fren diski işareti: ince halka, göbek, delikler ve sarı kaliper. Fren arttıkça halka kızarır, kaliper kırmızıya döner ve
    /// diske bastırır. Ekranın her yeri frendir; işaret yalnız hatırlatır.
    /// </summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class FrenDiski : MaskableGraphic
    {
        float _fren;
        /// <summary>Frenin görünen şiddeti (0..1).</summary>
        public float Fren { get => _fren; set { value = Mathf.Clamp01(value); if (Mathf.Approximately(value, _fren)) return; _fren = value; SetVerticesDirty(); } }

        float _enerji;
        /// <summary>Frende biriken, bırakınca itişe dönüşen enerji (0..1): diskin çevresindeki sarı yay.</summary>
        public float Enerji { get => _enerji; set { value = Mathf.Clamp01(value); if (Mathf.Abs(value - _enerji) < .004f && value > 0f && value < 1f) return; if (Mathf.Approximately(value, _enerji)) return; _enerji = value; SetVerticesDirty(); } }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            float r = GetPixelAdjustedRect().width * .5f, b = _fren;
            var hat = new Color(1f, Mathf.Lerp(1f, .33f, b), Mathf.Lerp(1f, .24f, b), .62f + .38f * b);
            var kal = b > .1f ? new Color(.925f, .227f, .157f, .75f + .25f * b) : new Color(1f, .769f, .122f, .92f);
            var golge = new Color(.03f, .055f, .125f, .58f);
            Yay(vh, r * .69f, r * 1.38f, 0f, 360f, 48, new Color(.03f, .055f, .125f, .34f), 4f);   // koyu zemin: kar ve kumda da seçilir
            Yay(vh, r, r * .11f, 0f, 360f, 48, golge, 6f, -3f);
            Yay(vh, r, r * .11f, 0f, 360f, 48, hat, 1.2f);
            if (_enerji > .01f) { float z = 360f * _enerji; Yay(vh, r * 1.24f, r * .13f, 90f - z, 90f, 48, golge, 6f, -3f); Yay(vh, r * 1.24f, r * .13f, 90f - z, 90f, 48, Color.Lerp(new Color(1f, .77f, .12f, .95f), new Color(1f, .97f, .86f, 1f), _enerji), 1.2f); }
            Yay(vh, r * .42f, r * .078f, 0f, 360f, 32, hat, 1.2f);
            for (int i = 0; i < 10; i++)
            {
                float a = i / 10f * Mathf.PI * 2f; var o = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * r * .71f;
                Yay(vh, r * .0275f, r * .055f, 0f, 360f, 8, new Color(hat.r, hat.g, hat.b, hat.a * .9f), 1f, 0f, o);
            }
            float kr = r * (1.02f - .04f * b), kg = r * (.30f + .06f * b);
            Yay(vh, kr, kg, 14.3f, 77.3f, 18, golge, 6f, -3f);
            Yay(vh, kr, kg, 14.3f, 77.3f, 18, kal, 1.2f);
        }

        // yarıçap ortası r, kalınlık g; iki kenarda y px yumuşama
        void Yay(VertexHelper vh, float r, float g, float a0, float a1, int n, Color c, float y, float kay = 0f, Vector2 o = default)
        {
            c *= color; var s = new Color(c.r, c.g, c.b, 0f); int b = vh.currentVertCount; o += rectTransform.rect.center + new Vector2(0f, kay);
            float r0 = Mathf.Max(0f, r - g * .5f), r1 = r + g * .5f;
            for (int i = 0; i <= n; i++)
            {
                float a = Mathf.Lerp(a0, a1, i / (float)n) * Mathf.Deg2Rad; var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                vh.AddVert(o + d * Mathf.Max(0f, r0 - y), s, Vector4.zero); vh.AddVert(o + d * r0, c, Vector4.zero); vh.AddVert(o + d * r1, c, Vector4.zero); vh.AddVert(o + d * (r1 + y), s, Vector4.zero);
                if (i == 0) continue;
                int q = b + i * 4;
                for (int k = 0; k < 3; k++) { vh.AddTriangle(q - 4 + k, q - 3 + k, q + 1 + k); vh.AddTriangle(q - 4 + k, q + 1 + k, q + k); }
            }
        }
    }
}
