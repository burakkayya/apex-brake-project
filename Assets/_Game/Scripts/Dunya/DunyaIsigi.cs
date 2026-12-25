using UnityEngine;
using UnityEngine.Rendering;

namespace ApexBrake.Dunya
{
    /// <summary>Bölümün ışığı: gök dokusu (bir kez çizilir), yöne göre gök ışığı, güneş, sis ve renk düzeltme. Bütün Dunya gölgelendiricileri okur.</summary>
    public sealed class DunyaIsigi : System.IDisposable
    {
        public RenderTexture Gok { get; private set; }
        Texture2D _gurultu;

        static readonly int IdOrtam = Shader.PropertyToID("_DnOrtam");

        public static Shader Golge(string ad)
        {
            var s = Resources.Load<Shader>("Golge/" + ad);
            if (s == null) throw new System.InvalidOperationException("Golgelendirici yok: " + ad);
            return s;
        }

        public DunyaIsigi(DunyaBolum b, bool magara, int genislik = 2048)
        {
            GokPisir(b, genislik);
            _gurultu = GurultuYap();
            Shader.SetGlobalTexture("_DnGurultu", _gurultu);
            Shader.SetGlobalVector("_DnGunes", b.Gunes);
            Shader.SetGlobalVector("_DnGunesRenk", b.GunesRengi * b.GunesSiddeti);
            Shader.SetGlobalVectorArray(IdOrtam, Ortam(b));
            Shader.SetGlobalVector("_DnSek", new Vector3(.34f, .31f, .25f) * (1.8f * b.GokSiddeti));
            Shader.SetGlobalVector("_DnSis", new Vector4(b.Sis.x, b.Sis.y, b.Sis.z, b.SisYogunlugu));
            Shader.SetGlobalVector("_DnAyar", new Vector4(b.Pozlama, 1.14f, 1.08f, b.Isima));
            Shader.SetGlobalVector("_DnGece", new Vector4(b.CamIsik, b.Lambali ? 1f : 0f, 1f, b.Islak ? 1f : 0f));
            var y = new Color32(0x4d, 0x54, 0x50, 255); var yl = ((Color)y).linear;
            Shader.SetGlobalVector("_DnYansimaYer", new Vector4(yl.r, yl.g, yl.b, 0));
            Shader.SetGlobalVector("_DnBulutIsik", b.BulutIsik);
            Shader.SetGlobalVector("_DnBulutGolge", b.BulutGolge);
            Shader.SetGlobalVector("_DnSimsek", Vector4.zero);
        }

        /// <summary>Altı yön için gök ışığı: üst yarı kürede eşit dağılmış yönlerin kosinüs ağırlıklı ortalaması.</summary>
        static Vector4[] Ortam(DunyaBolum b)
        {
            var e = new[] { Vector3.right, Vector3.left, Vector3.up, Vector3.down, Vector3.forward, Vector3.back };
            var o = new Vector4[6]; const int N = 1024;
            for (int i = 0; i < N; i++)
            {
                float y = .015f + .985f * (i + .5f) / N, a = i * 2.39996323f, r = Mathf.Sqrt(1f - y * y);
                var d = new Vector3(Mathf.Cos(a) * r, y, Mathf.Sin(a) * r);
                float t = Mathf.Pow(1f - y, 2.6f), g = Mathf.Pow(Mathf.Max(0f, Vector3.Dot(d, b.Gunes)), 6f) * .9f;
                var c = b.IsikTepe * (1f - t) + b.IsikUfuk * t + b.IsikGunes * g;
                for (int k = 0; k < 6; k++) o[k] += (Vector4)(c * Mathf.Max(0f, Vector3.Dot(e[k], d)));
            }
            for (int k = 0; k < 6; k++) o[k] *= 2f * b.GokSiddeti / N;   // 5/6 geçiş × 2,4
            return o;
        }

        void GokPisir(DunyaBolum b, int w)
        {
            var f = SystemInfo.IsFormatSupported(UnityEngine.Experimental.Rendering.GraphicsFormat.B10G11R11_UFloatPack32, UnityEngine.Experimental.Rendering.GraphicsFormatUsage.Render)
                ? RenderTextureFormat.RGB111110Float : RenderTextureFormat.DefaultHDR;
            Gok = new RenderTexture(w, w / 4, 0, f, RenderTextureReadWrite.Linear)
            { name = "Gok", useMipMap = true, autoGenerateMips = false, wrapModeU = TextureWrapMode.Repeat, wrapModeV = TextureWrapMode.Clamp, filterMode = FilterMode.Trilinear, hideFlags = HideFlags.DontSave };
            Gok.Create();
            var m = new Material(Golge("DunyaGokPisir")) { hideFlags = HideFlags.DontSave };
            m.SetVector("_Gs", b.Gunes); m.SetVector("_GTepe", b.Tepe); m.SetVector("_GOrta", b.Orta); m.SetVector("_GUfuk", b.Ufuk); m.SetVector("_GHale", b.Hale);
            m.SetVector("_GRenk", b.GunesRengi); m.SetVector("_GBulut", b.BulutIsik); m.SetVector("_GBulutsu", b.Bulutsu);
            m.SetVector("_GTur", new Vector4(b.Kuzey, b.Doga == "yildiz" || b.Bulutsu.x + b.Bulutsu.y + b.Bulutsu.z > 0f ? 1f : 0f, b.Doga == "gokkusagi" ? 1f : 0f, 0f));
            using (var c = new CommandBuffer { name = "Gok" })
            {
                c.SetRenderTarget(Gok, 0, CubemapFace.Unknown, 0);
                c.DrawProcedural(Matrix4x4.identity, m, 0, MeshTopology.Triangles, 3);
                c.GenerateMips(Gok);
                Graphics.ExecuteCommandBuffer(c);
            }
            DunyaPaketi.Yok(m);
            Shader.SetGlobalTexture("_DnGok", Gok);
        }

        // r: yumuşak gürültü (piksel başına bir düğüm), g: ince tane; ikisi de döşenir
        static Texture2D GurultuYap()
        {
            const int n = 256; var r = new System.Random(11); var a = new float[n * n]; var c = new Color32[n * n];
            for (int i = 0; i < a.Length; i++) a[i] = (float)r.NextDouble();
            float K(int x, int y) => a[((y + n) % n) * n + (x + n) % n];
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
            {
                float g = (K(x, y) * 2f + K(x + 1, y) + K(x - 1, y) + K(x, y + 1) + K(x, y - 1)) / 6f;
                c[y * n + x] = new Color32((byte)(a[y * n + x] * 255f), (byte)(Mathf.Clamp01(.5f + (g - .5f) * 1.5f) * 255f), 0, 255);
            }
            var t = new Texture2D(n, n, TextureFormat.RGBA32, true, true) { name = "Gurultu", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, anisoLevel = 4, hideFlags = HideFlags.DontSave };
            t.SetPixels32(c); t.Apply(true, true);
            return t;
        }

        public void Dispose() { if (Gok != null) Gok.Release(); DunyaPaketi.Yok(Gok); DunyaPaketi.Yok(_gurultu); Gok = null; _gurultu = null; }
    }
}
