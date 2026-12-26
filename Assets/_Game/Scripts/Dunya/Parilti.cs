using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

namespace ApexBrake.Dunya
{
    /// <summary>
    /// Işık taşması (bloom) ve güneş huzmesi: neon, lav, far, stop, alev ve pencere ışığı çevresine yayılır; güneş kadrajdayken ışık ağaç ve
    /// binaların arasından süzülür. Yalnız ışıyan yüzey parlar (görüntünün alfasındaki pay), onun için kar ve bulut patlamaz. Yalnız sunumdur.
    /// </summary>
    [ExecuteAlways, RequireComponent(typeof(Camera))]
    public sealed class Parilti : MonoBehaviour
    {
        public static bool Acik = true;
        public Vector3 Gunes = Vector3.up;
        /// <summary>Taşma ve huzme gücü.</summary>
        public float Tasma = 0.85f, HuzmeGucu = 1.15f;

        Camera _k; Material _m; Gecis _g;

        public static void Bagla(Camera c, Vector3 gunes) { if (!c.TryGetComponent<Parilti>(out var p)) p = c.gameObject.AddComponent<Parilti>(); p.Gunes = gunes; }

        void OnEnable() { _k = GetComponent<Camera>(); RenderPipelineManager.beginCameraRendering += Ciz; }
        void OnDisable() { RenderPipelineManager.beginCameraRendering -= Ciz; }
        void OnDestroy() { DunyaPaketi.Yok(_m); }

        void Ciz(ScriptableRenderContext _, Camera c)
        {
            if (c != _k || !Acik) return;
            if (_m == null) { _m = new Material(DunyaIsigi.Golge("DunyaParilti")) { hideFlags = HideFlags.DontSave }; _g = new Gecis(_m); }
            var q = c.WorldToViewportPoint(c.transform.position + Gunes * 1000f); float dis = Mathf.Max(Mathf.Abs(q.x - .5f), Mathf.Abs(q.y - .5f)) - .5f;
            _g.Gunes = new Vector4(q.x, q.y, q.z > 0f ? Mathf.Clamp01(1f - dis / .12f) : 0f, c.aspect); _g.Ayar = new Vector4(Tasma, HuzmeGucu, 0f, 0f);
            c.GetUniversalAdditionalCameraData().scriptableRenderer.EnqueuePass(_g);
        }

        sealed class Gecis : ScriptableRenderPass
        {
            static readonly int Boy = Shader.PropertyToID("_PrBoy"), GunesId = Shader.PropertyToID("_PrGunes"), AyarId = Shader.PropertyToID("_PrAyar"), Alt = Shader.PropertyToID("_PrAlt"), HuzmeId = Shader.PropertyToID("_PrHuzme");
            readonly Material _mat; readonly MaterialPropertyBlock[] _b = new MaterialPropertyBlock[9];
            public Vector4 Gunes, Ayar;
            sealed class Veri { public TextureHandle Kaynak, Ek; public Material Mat; public MaterialPropertyBlock Blok; public int Adim, EkAd; }

            public Gecis(Material m)
            {
                _mat = m; renderPassEvent = RenderPassEvent.BeforeRenderingPostProcessing - 1; requiresIntermediateTexture = true; profilingSampler = new ProfilingSampler("Parilti");   // hız izinden önce: ışık da onunla uzar
                for (int i = 0; i < _b.Length; i++) _b[i] = new MaterialPropertyBlock();
            }

            void Adim(RenderGraph rg, int no, string ad, TextureHandle kaynak, Vector2 boy, TextureHandle hedef, int adim, TextureHandle ek = default, int ekAd = 0, bool ustune = false)
            {
                using (var p = rg.AddRasterRenderPass<Veri>(ad, out var v, profilingSampler))
                {
                    v.Kaynak = kaynak; v.Ek = ek; v.EkAd = ekAd; v.Mat = _mat; v.Adim = adim; v.Blok = _b[no];
                    v.Blok.SetVector(Boy, new Vector4(1f / boy.x, 1f / boy.y, 0f, 0f)); v.Blok.SetVector(GunesId, Gunes); v.Blok.SetVector(AyarId, Ayar);
                    p.UseTexture(kaynak); if (ek.IsValid()) p.UseTexture(ek);
                    p.SetRenderAttachment(hedef, 0, ustune ? AccessFlags.ReadWrite : AccessFlags.WriteAll);
                    p.SetRenderFunc(static (Veri d, RasterGraphContext c) =>
                    {
                        d.Blok.SetTexture(Shader.PropertyToID("_BlitTexture"), d.Kaynak); d.Blok.SetVector(Shader.PropertyToID("_BlitScaleBias"), new Vector4(1f, 1f, 0f, 0f)); if (d.EkAd != 0) d.Blok.SetTexture(d.EkAd, d.Ek);
                        c.cmd.DrawProcedural(Matrix4x4.identity, d.Mat, d.Adim, MeshTopology.Triangles, 3, 1, d.Blok);
                    });
                }
            }

            public override void RecordRenderGraph(RenderGraph rg, ContextContainer fd)
            {
                var rd = fd.Get<UniversalResourceData>(); if (rd.isActiveTargetBackBuffer) return;
                var goruntu = rd.activeColorTexture; var d = rg.GetTextureDesc(goruntu); var tam = new Vector2(d.width, d.height);
                d.clearBuffer = false; d.msaaSamples = MSAASamples.None; d.depthBufferBits = DepthBits.None; d.filterMode = FilterMode.Bilinear; d.wrapMode = TextureWrapMode.Clamp;
                d.format = SystemInfo.IsFormatSupported(GraphicsFormat.B10G11R11_UFloatPack32, GraphicsFormatUsage.Render) ? GraphicsFormat.B10G11R11_UFloatPack32 : GraphicsFormat.R8G8B8A8_SRGB;
                TextureHandle Yap(string ad, int bol, out Vector2 b) { var q = d; q.name = ad; q.width = Mathf.Max(1, d.width / bol); q.height = Mathf.Max(1, d.height / bol); b = new Vector2(q.width, q.height); return rg.CreateTexture(q); }
                var t4 = Yap("Parilti4", 4, out var b4); var t8 = Yap("Parilti8", 8, out var b8); var t16 = Yap("Parilti16", 16, out var b16); var t32 = Yap("Parilti32", 32, out var b32); var u16 = Yap("PariltiU16", 16, out _); var u8 = Yap("PariltiU8", 8, out _);
                Adim(rg, 0, "Parilti isiyan", goruntu, tam, t4, 0);
                Adim(rg, 1, "Parilti 8", t4, b4, t8, 1); Adim(rg, 2, "Parilti 16", t8, b8, t16, 1); Adim(rg, 3, "Parilti 32", t16, b16, t32, 1);
                Adim(rg, 4, "Parilti geri 16", t32, b32, u16, 2, t16, Alt); Adim(rg, 5, "Parilti geri 8", u16, b16, u8, 2, t8, Alt);
                TextureHandle h = rg.defaultResources.blackTexture; if (Gunes.z > .01f && Ayar.y > 0f) { var y = Yap("PariltiHuzme", 8, out _); h = Yap("PariltiHuzme2", 8, out _); Adim(rg, 6, "Gunes huzmesi", t8, b8, y, 3); Adim(rg, 7, "Gunes huzmesi 2", y, b8, h, 4); }
                Adim(rg, 8, "Parilti ekle", u8, b8, goruntu, 5, h, HuzmeId, true);
            }
        }
    }
}
