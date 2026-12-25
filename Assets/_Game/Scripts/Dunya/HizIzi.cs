using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.RenderGraphModule.Util;
using UnityEngine.Rendering.Universal;
using ApexBrake.Racing;

namespace ApexBrake.Dunya
{
    /// <summary>
    /// Hız kimliği: araba hızlandıkça görüntü, gittiği noktadan dışarı ışık çizgilerine uzar; frene basınca bir anda netleşir. Şiddet
    /// hızla kesintisiz büyür. Yalnız sunumdur. Çizim, kamera kurulurken eklenen tek bir tam ekran geçişidir (şiddet yoksa hiç çalışmaz).
    /// </summary>
    [DefaultExecutionOrder(200)]
    public sealed class HizIzi : MonoBehaviour
    {
        public RaceManager race;
        public Camera kamera;
        /// <summary>Ayarlardaki sakin görüntü seçeneği şiddeti azaltır.</summary>
        public static float Carpan => GameSettings.CalmOn ? .35f : 1f;
        public float Siddet => _guc;

        public DunyaSahnesi sahne; RaceAudio _ses; ChaseCameraRig _kamera; float _onceki;
        Material _m; Gecis _g; DunyaHava _cizgi; float _guc, _faz, _net = 1f; Vector2 _kacis = new Vector2(.5f, .5f);
        static readonly int K = Shader.PropertyToID("_HzK"), A = Shader.PropertyToID("_HzA"), P = Shader.PropertyToID("_HzP");

        void OnEnable() { RenderPipelineManager.beginCameraRendering += Ciz; }
        void OnDisable() { RenderPipelineManager.beginCameraRendering -= Ciz; }

        void LateUpdate()
        {
            if (race == null || kamera == null || race.Racers.Count == 0) return;
            if (_m == null) { _m = new Material(DunyaIsigi.Golge("DunyaHizIzi")) { hideFlags = HideFlags.DontSave }; _g = new Gecis(_m); _cizgi = DunyaHava.Cizgi(transform, kamera.transform); }
            var o = race.Player; var motor = o.Motor; if (motor == null) return;
            float dt = Time.deltaTime; var v = motor.Body.linearVelocity; float hiz = v.magnitude;
            bool yarista = race.State == RaceState.Racing && !o.IsOut && !o.Finished;
            _net = yarista ? Mathf.MoveTowards(_net, motor.BrakePressure, dt * (motor.BrakePressure > _net ? 9f : 2.6f)) : Mathf.MoveTowards(_net, 1f, dt * 1.5f);
            float s = Mathf.Clamp01((hiz - 10f) / 36f), iste = Mathf.Pow(s, 1.25f) * (1f - _net) + (motor.Releasing ? .30f * motor.ReleaseStrength : 0f);
            UstGecit(o.Distance, hiz, yarista);
            _guc = Mathf.Lerp(_guc, iste, 1f - Mathf.Exp(-dt * (iste < _guc ? 14f : 5f)));
            _cizgi.Opak = Mathf.Clamp01((_guc - .12f) * 1.5f) * Carpan;
            if (hiz > 3f)
            {
                var q = kamera.WorldToViewportPoint(kamera.transform.position + v / hiz * 80f);
                if (q.z > 0f) _kacis = Vector2.Lerp(_kacis, new Vector2(Mathf.Clamp(q.x, .1f, .9f), Mathf.Clamp(q.y, .25f, .8f)), 1f - Mathf.Exp(-dt * 9f));
            }
            var t = motor.transform; Vector3 orta = t.position + Vector3.up * .35f; var c = kamera.WorldToViewportPoint(orta);
            float en = 0f, boy = 0f;
            for (int i = 0; i < 8; i++)
            {
                var k = kamera.WorldToViewportPoint(orta + t.right * ((i & 1) == 0 ? -1.02f : 1.02f) + t.forward * ((i & 2) == 0 ? -2.1f : 1.6f) + Vector3.up * ((i & 4) == 0 ? -.8f : .75f));
                en = Mathf.Max(en, Mathf.Abs(k.x - c.x)); boy = Mathf.Max(boy, Mathf.Abs(k.y - c.y));
            }
            _m.SetVector(K, new Vector4(_kacis.x, _kacis.y, _guc * Carpan, kamera.aspect));
            _m.SetVector(A, new Vector4(c.x, c.y, Mathf.Max(.02f, en), Mathf.Max(.02f, boy)));
            _faz = Mathf.Repeat(_faz + dt * (.35f + hiz * .02f), 160f);   // biriken evre: hız değişince desen sıçramaz
            _m.SetVector(P, new Vector4(_faz / 16f, 0f, 0f, 0f));
        }

        // köprünün, takın altından geçerken: kısa hava vuruşu ve hafif sarsıntı
        void UstGecit(float d, float hiz, bool yarista)
        {
            if (sahne != null && yarista && d > _onceki && d - _onceki < 10f) foreach (float s in sahne.UstYerler) if (_onceki < s && d >= s)
            {
                if (_ses == null) _ses = FindAnyObjectByType<RaceAudio>(); if (_ses != null) _ses.UstGecit();
                if (_kamera == null) _kamera = kamera.GetComponent<ChaseCameraRig>(); if (_kamera != null) _kamera.Shake(.28f * Mathf.Clamp01(hiz / 34f));
            }
            _onceki = d;
        }

        void Ciz(ScriptableRenderContext _, Camera c)
        {
            if (c != kamera || _g == null || _guc * Carpan < .02f) return;
            c.GetUniversalAdditionalCameraData().scriptableRenderer.EnqueuePass(_g);
        }

        void OnDestroy() { DunyaPaketi.Yok(_m); }

        sealed class Gecis : ScriptableRenderPass
        {
            readonly Material _mat;
            public Gecis(Material m) { _mat = m; renderPassEvent = RenderPassEvent.BeforeRenderingPostProcessing; requiresIntermediateTexture = true; profilingSampler = new ProfilingSampler("HizIzi"); }

            public override void RecordRenderGraph(RenderGraph rg, ContextContainer fd)
            {
                var rd = fd.Get<UniversalResourceData>(); if (rd.isActiveTargetBackBuffer) return;
                var kaynak = rd.activeColorTexture; var d = rg.GetTextureDesc(kaynak); d.name = "HizIzi"; d.clearBuffer = false; d.msaaSamples = MSAASamples.None; d.depthBufferBits = DepthBits.None;
                var hedef = rg.CreateTexture(d); rg.AddBlitPass(new RenderGraphUtils.BlitMaterialParameters(kaynak, hedef, _mat, 0), "HizIzi"); rd.cameraColor = hedef;
            }
        }
    }
}
