using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Araç efektleri ve sesi (sunum; sonucu etkilemez):
    /// - Lastik dumanı: kayan / patinaj yapan / kilitlenen tekerin altından (paket prefab'ı, dünya uzayında).
    /// - Lastik izi (yalnızca arka tekerler): kayma sürdükçe yola yatık şerit bırakır; kayma bitince iz kopar ve <see cref="VehicleFxSet.skidTime"/>
    ///   sonra silinir (her kayma ayrı parça; araya düz çizgi çekilmez).
    /// - Motor sesi: perde vites kutusunun devrinden; yukarı viteste devir düşer, geçişte ses kısa süre kısılır.
    /// - Lastik sesi: en çok kayan tekerin şiddetiyle.
    /// </summary>
    [RequireComponent(typeof(VehicleMotor))]
    public sealed class VehicleFx : MonoBehaviour
    {
        public const int MaxSkidSegments = 24;

        VehicleFxSet _fx;
        VehicleMotor _motor;
        VehicleTelemetry _tel;
        bool _player;
        float _classPitch = 1f;
        readonly ParticleSystem[] _smoke = new ParticleSystem[4];
        readonly TrailRenderer[] _skid = new TrailRenderer[4];
        readonly float[] _skidOffTimer = new float[4];
        /// <summary>İz başlama / bitme eşikleri (kayma şiddeti); arada kalınca iz kopmaz (titreyen kısa parçalar olmasın).</summary>
        public const float SkidOn = 0.2f, SkidOff = 0.08f, SkidOffDelay = 0.15f;
        readonly Queue<GameObject> _segments = new Queue<GameObject>();
        readonly TrailRenderer[] _ring = new TrailRenderer[MaxSkidSegments];   // iz parçaları havuzu (yarış boyunca nesne üretilmez)
        int _ringNext;
        AudioSource _engine, _screech;
        SkinWheels _skinWheels;
        float _shiftDip;

        /// <summary>Teker başına son kayma şiddeti (0..1); test ve ölçüm için.</summary>
        public readonly float[] Slip = new float[4];
        public bool IsSkidding(int i) => i >= 0 && i < 4 && _skid[i] != null;
        public int ActiveSegments => _segments.Count;
        public AudioSource EngineSource => _engine;

        public void Bind(VehicleFxSet fx, bool isPlayer)
        {
            _fx = fx;
            _player = isPlayer;
            _motor = GetComponent<VehicleMotor>();
            _tel = GetComponent<VehicleTelemetry>();
            var vis = GetComponent<VehicleVisual>();
            if (vis != null && fx != null && fx.smokePrefab != null) vis.DisableBuiltInSmoke();
            _motor.GearChanged -= OnGear;
            _motor.GearChanged += OnGear;

            for (int i = 0; i < 4; i++)
            {
                if (_smoke[i] != null) Destroy(_smoke[i].gameObject);
                _smoke[i] = null;
                if (fx == null || fx.smokePrefab == null) continue;
                var go = Instantiate(fx.smokePrefab, transform);
                go.name = "TireSmoke_" + i;
                go.SetActive(true);
                var ps = go.GetComponentInChildren<ParticleSystem>();
                if (ps == null) { Destroy(go); continue; }
                var main = ps.main;
                main.simulationSpace = ParticleSystemSimulationSpace.World;
                main.playOnAwake = true;
                main.startSizeMultiplier *= fx.smokeSize;
                main.startLifetimeMultiplier *= fx.smokeLifetime;
                var em = ps.emission;
                em.rateOverTime = 0f;
                em.rateOverDistance = 0f;                          // ışınlamada (start/yeniden doğma) duman patlamasın
                em.SetBursts(new ParticleSystem.Burst[0]);
                ps.Clear(true);
                foreach (var r in go.GetComponentsInChildren<ParticleSystemRenderer>(true))
                {
                    if (fx.smokeMaterial != null) r.sharedMaterial = fx.smokeMaterial;
                    if (fx.smokeBillboard) r.renderMode = ParticleSystemRenderMode.Billboard;
                }
                ps.Play();
                _smoke[i] = ps;
            }

            if (_engine == null) _engine = MakeSource("Engine");
            if (_screech == null) _screech = MakeSource("Screech");
            Setup(_engine, fx != null ? fx.engineClip : null, isPlayer ? 0f : 1f);
            Setup(_screech, fx != null ? fx.screechClip : null, isPlayer ? 0.2f : 1f);
        }

        /// <summary>Sınıfın ses karakteri (perde çarpanı).</summary>
        public void SetClassPitch(float pitch) => _classPitch = Mathf.Clamp(pitch, 0.5f, 1.6f);

        AudioSource MakeSource(string name)
        {
            var go = new GameObject("Audio_" + name);
            go.transform.SetParent(transform, false);
            var a = go.AddComponent<AudioSource>();
            a.loop = true; a.playOnAwake = false; a.dopplerLevel = 0.2f;
            a.rolloffMode = AudioRolloffMode.Linear; a.minDistance = 8f; a.maxDistance = 90f;
            return a;
        }

        static void Setup(AudioSource a, AudioClip clip, float spatial)
        {
            a.clip = clip;
            a.spatialBlend = spatial;
            a.volume = 0f;
            if (clip != null && !a.isPlaying) a.Play();
        }

        AudioSource _sfx;

        void OnGear(int from, int to)
        {
            if (to <= from) return;
            _shiftDip = 1f;
            if (_sfx == null) { _sfx = MakeSource("Sfx"); _sfx.loop = false; _sfx.spatialBlend = _player ? 0f : 1f; }
            float vol = (_player ? 0.55f : 0.3f) * GameSettings.Sfx;
            _sfx.PlayOneShot(SfxSynth.GearClunk(), vol);
            if (to >= 3) _sfx.PlayOneShot(SfxSynth.TurboBlowOff(), vol * 0.7f);   // düşük viteslerde turbo basıncı yok
        }

        void Update()
        {
            if (_fx == null || _motor == null) return;
            float dt = Time.deltaTime;
            var body = _motor.Body;
            float speed = body != null ? body.linearVelocity.magnitude : 0f;
            float slipAngle = _tel != null ? Mathf.Abs(_tel.SlipAngleDeg) : 0f;
            float maxSlip = 0f;

            for (int i = 0; i < 4; i++)
            {
                var w = _motor.Wheels[i];
                WheelHit hit = default;
                bool grounded = w != null && w.GetGroundHit(out hit);
                float k = 0f;
                if (grounded && speed > 4f && _motor.EngineOn)
                {
                    float side = Mathf.InverseLerp(_fx.sideSlipStart, _fx.sideSlipFull, Mathf.Abs(hit.sidewaysSlip));
                    float fwd = Mathf.InverseLerp(_fx.forwardSlipStart, _fx.forwardSlipFull, Mathf.Abs(hit.forwardSlip));
                    float drift = Mathf.InverseLerp(7f, 18f, slipAngle);
                    k = Mathf.Max(side, fwd, drift);
                    if (_motor.Drifting) k = Mathf.Max(k, VehicleMotor.IsFront(i) ? 0.15f : 0.85f);   // driftte arka tekerler iz ve duman bırakır; öndekiler yalnızca kendileri kayarsa
                }
                Slip[i] = k;
                maxSlip = Mathf.Max(maxSlip, k);

                // Görünen lastik konumu (görsel drift arkayı dışarı savurur).
                if (_skinWheels == null) _skinWheels = GetComponent<SkinWheels>();
                var cp = _skinWheels != null ? _skinWheels.ContactPoint(i) : null;
                if (grounded && cp.HasValue) hit.point = new Vector3(cp.Value.x, hit.point.y, cp.Value.z);

                var ps = _smoke[i];
                if (ps != null)
                {
                    if (grounded) ps.transform.position = hit.point + Vector3.up * 0.12f;
                    var em = ps.emission;
                    em.rateOverTime = k * _fx.smokeRate * (VehicleMotor.IsFront(i) ? 0.5f : 1f);
                }

                // Yalnızca arka tekerler iz bırakır (ön teker izleri dağınık ve çirkin görünüyor).
                bool on = !VehicleMotor.IsFront(i) && (_skid[i] != null ? k > SkidOff : k > SkidOn);
                if (_skid[i] != null && !on) { _skidOffTimer[i] += Time.deltaTime; on = _skidOffTimer[i] < SkidOffDelay; }
                else _skidOffTimer[i] = 0f;
                UpdateSkid(i, grounded, hit, on);
            }

            UpdateAudio(dt, maxSlip, speed);
        }

        void UpdateSkid(int i, bool grounded, WheelHit hit, bool on)
        {
            var cur = _skid[i];
            if (on && grounded && _fx.skidMaterial != null)
            {
                if (cur == null) cur = _skid[i] = StartSegment();
                cur.transform.position = hit.point + hit.normal * 0.025f;
                var fwd = Vector3.ProjectOnPlane(transform.forward, hit.normal);
                if (fwd.sqrMagnitude > 1e-4f) cur.transform.rotation = Quaternion.LookRotation(hit.normal, fwd);
            }
            else if (cur != null)
            {
                cur.emitting = false;      // iz solarak kalır; parça havuza döner ve sırası gelince yeniden kullanılır
                _skid[i] = null;
            }
        }

        TrailRenderer StartSegment()
        {
            var t = _ring[_ringNext];
            if (t == null)
            {
                var go = new GameObject("Skid_" + name);
                t = go.AddComponent<TrailRenderer>();
                t.minVertexDistance = 0.25f;
                t.alignment = LineAlignment.TransformZ;   // dönüş: z = yol normali → şerit yola yatık
                t.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                t.receiveShadows = false;
                t.numCapVertices = 0;
                _ring[_ringNext] = t;
                _segments.Enqueue(go);
            }
            _ringNext = (_ringNext + 1) % MaxSkidSegments;
            t.time = _fx.skidTime;
            t.widthMultiplier = _fx.skidWidth;
            t.sharedMaterial = _fx.skidMaterial;
            if (_fx.skidColor != null) t.colorGradient = _fx.skidColor;
            t.Clear();
            t.emitting = true;
            return t;
        }

        void UpdateAudio(float dt, float maxSlip, float speed)
        {
            _shiftDip = Mathf.MoveTowards(_shiftDip, 0f, dt * 4f);
            if (_engine != null && _engine.clip != null)
            {
                float rpm = _motor.EngineOn ? _motor.Rpm : 0.1f;
                float pitch = Mathf.Lerp(_fx.pitchIdle, _fx.pitchMax, rpm) * _classPitch;
                _engine.pitch = Mathf.Lerp(_engine.pitch, pitch, 1f - Mathf.Exp(-dt * 18f));
                float baseVol = _player ? _fx.playerEngineVolume : _fx.botEngineVolume;
                float load = _motor.EngineOn && !_motor.Brake ? 1f : 0.65f;
                if (_motor.Shifting) load *= 0.6f;
                _engine.volume = baseVol * load * (1f - 0.35f * _shiftDip) * GameSettings.Sfx;
            }
            if (_screech != null && _screech.clip != null)
            {
                float target = maxSlip > 0.15f && speed > 5f ? _fx.screechVolume * Mathf.Clamp01(maxSlip) * (_player ? 1f : 0.7f) * GameSettings.Sfx : 0f;
                _screech.volume = Mathf.MoveTowards(_screech.volume, target, dt * 3f);
            }
        }

        void OnDestroy()
        {
            if (_motor != null) _motor.GearChanged -= OnGear;
            while (_segments.Count > 0) { var g = _segments.Dequeue(); if (g != null) Destroy(g); }
        }
    }
}
