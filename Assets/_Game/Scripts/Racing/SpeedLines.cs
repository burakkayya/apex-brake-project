using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Hız çizgileri (yalnızca sunum): oyuncu hızlandıkça kameranın önünde, ekranın kenarlarına doğru ince beyaz çizgiler
    /// doğar ve kameraya doğru akar. Ekranın ortası (yol ve araç) boş kalır. Hız <see cref="startSpeed"/> altındayken,
    /// geri sayımda ve bitişte çizgi doğmaz. Yarışın sonucunu etkilemez.
    /// </summary>
    [RequireComponent(typeof(Camera))]
    public sealed class SpeedLines : MonoBehaviour
    {
        public RaceManager race;
        public Material lineMaterial;
        [Tooltip("Çizgilerin başladığı hız (m/s)")]
        public float startSpeed = 20f;
        [Tooltip("Çizgilerin tam yoğunluğa ulaştığı hız (m/s)")]
        public float fullSpeed = 40f;
        [Tooltip("Tam hızda saniyede doğan çizgi")]
        public float maxRate = 90f;
        public float spawnDistance = 24f;
        [Tooltip("Ekran yarı yüksekliğine oranla boş bırakılan merkez ve çizgilerin en dış konumu")]
        public float innerRadius = 0.45f, outerRadius = 1.05f;
        public float drift = 18f;                // m/s, kameraya doğru ek akış
        public float maxAlpha = 0.7f;

        Camera _cam;
        ParticleSystem _ps;
        float _carry;
        System.Random _rnd = new System.Random(5);

        void Awake()
        {
            _cam = GetComponent<Camera>();
            var go = new GameObject("SpeedLines");
            go.transform.SetParent(transform, false);
            _ps = go.AddComponent<ParticleSystem>();
            _ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var main = _ps.main;
            main.loop = false;
            main.playOnAwake = false;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.startSpeed = 0f;
            main.startSize = 0.06f;
            main.maxParticles = 400;
            var em = _ps.emission; em.enabled = false;
            var shape = _ps.shape; shape.enabled = false;
            var r = go.GetComponent<ParticleSystemRenderer>();
            r.renderMode = ParticleSystemRenderMode.Stretch;
            r.velocityScale = 0.12f;
            r.cameraVelocityScale = 0.12f;
            r.lengthScale = 2f;
            r.sharedMaterial = lineMaterial;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            _ps.Play();
        }

        /// <summary>Hıza göre 0..1 yoğunluk (test ve HUD için).</summary>
        public float Intensity(float speed) => Mathf.Clamp01((speed - startSpeed) / Mathf.Max(fullSpeed - startSpeed, 0.01f));

        void LateUpdate()
        {
            if (race == null || race.Racers.Count == 0 || _ps == null || lineMaterial == null) return;
            var p = race.Player;
            if (p.Motor == null || p.Motor.Body == null) return;
            bool active = race.State == RaceState.Racing && !p.Finished;
            var v = p.Motor.Body.linearVelocity;
            float speed = new Vector3(v.x, 0f, v.z).magnitude;
            float k = active ? Intensity(speed) : 0f;
            if (k <= 0f) { _carry = 0f; return; }

            _carry += maxRate * k * k * Time.deltaTime;
            int n = Mathf.FloorToInt(_carry);
            _carry -= n;
            var t = transform;
            float halfH = spawnDistance * Mathf.Tan(_cam.fieldOfView * 0.5f * Mathf.Deg2Rad);
            float halfW = halfH * _cam.aspect;
            float closing = speed + drift;
            var ep = new ParticleSystem.EmitParams();
            for (int i = 0; i < n; i++)
            {
                float ang = (float)_rnd.NextDouble() * Mathf.PI * 2f;
                float rad = Mathf.Lerp(innerRadius, outerRadius, Mathf.Sqrt((float)_rnd.NextDouble()));
                Vector3 local = new Vector3(Mathf.Cos(ang) * halfW * rad * 1.15f, Mathf.Sin(ang) * halfH * rad, spawnDistance);
                ep.position = t.TransformPoint(local);
                ep.velocity = -t.forward * drift;
                ep.startLifetime = spawnDistance / closing;
                ep.startColor = new Color(1f, 1f, 1f, maxAlpha * Mathf.Lerp(0.5f, 1f, k));
                ep.startSize = 0.10f + 0.08f * k;
                _ps.Emit(ep, 1);
            }
        }
    }
}
