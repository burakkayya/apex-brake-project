using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Araç efektleri ve sesi (sunum; sonucu etkilemez):
    /// - Lastik dumanı: kayan / patinaj yapan / kilitlenen tekerin altından (paket prefab'ı, dünya uzayında).
    /// - Lastik izi (yalnızca arka tekerler): kayma sürdükçe yola yatık şerit bırakır; kayma bitince iz kopar ve <see cref="VehicleFxSet.skidTime"/>
    ///   sonra silinir (her kayma ayrı parça; araya düz çizgi çekilmez).
    /// - Motor sesi: arabanın türüne göre (kaslı V8, turbo, dizel, elektrikli...); oyuncuda dört devrin kayıtları devire göre karışır, gazda ve frende ayrı.
    /// - Fren enerjisi: birikirken yükselen uğultu, bırakınca itişin sesi.
    /// - Lastik sesi: en çok kayan tekerin şiddetiyle; gevşek zeminde ayrı kayıt.
    /// - Oyuncuda ayrıca: zemin ve rüzgâr (hızla), sıçrama sonrası iniş, bariyere sürtme ve çarpma, yüksek devirde gaz kesince egzoz patlaması.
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
        AudioSource _engine, _screech, _bos, _zemin, _ruzgar, _surtme, _sarj;   // _bos: gaz kesik motor
        readonly AudioSource[] _gazB = new AudioSource[4], _bosB = new AudioSource[4]; float _azami = 7000f, _devir = .2f, _sarjSes;
        /// <summary>Geri sayımın ilerleyişi (0..1); yarış başlayınca −1. Araçlar beklerken gaza basıp bırakır.</summary>
        public static float GeriSayim = -1f;
        bool _kayitli, _frendi; float _hava, _dusus, _surt, _sonCarpma, _kenar, _kenarTitre;
        SkinWheels _skinWheels;
        float _shiftDip, _gaz;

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
            _motor.ReleaseStarted -= OnRelease; _motor.ReleaseStarted += OnRelease;
            _motor.Placed -= OnPlaced; _motor.Placed += OnPlaced;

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
            if (!_kayitli) Setup(_engine, SfxSynth.EngineLoop(), isPlayer ? 0f : 1f);
            ZeminSesi();
        }

        /// <summary>Dünyanın zemin ve lastik kayıtları.</summary>
        void ZeminSesi()
        {
            var b = SesBankasi.I; int d = SesBankasi.Dunya - 1; bool isPlayer = _player;
            Setup(_screech, b != null ? SesBankasi.Sec(b.kayma, d) : SfxSynth.ScreechLoop(), isPlayer ? 0.2f : 1f);
            if (!isPlayer || b == null) return;
            if (_zemin == null) { _zemin = MakeSource("Zemin"); _ruzgar = MakeSource("Ruzgar"); _surtme = MakeSource("Surtme"); _sarj = MakeSource("Sarj"); }
            Setup(_zemin, SesBankasi.Sec(b.zemin, d), 0f); Setup(_ruzgar, b.ruzgar, 0f); Setup(_surtme, b.surtunme, 0f); Setup(_sarj, b.sarj, 0f);
        }

        /// <summary>Arabanın motor kaydı (gazda ve gaz kesik); yoksa kodla üretilen motor sesi kalır.</summary>
        public void SetEngine(SesBankasi.Motor m)
        {
            if (!m.Var) return;
            if (_engine == null) _engine = MakeSource("Engine");
            if (_bos == null) _bos = MakeSource("EngineOff");
            _kayitli = true; _azami = m.azami; if (_screech != null) ZeminSesi(); float uzay = _player ? 0f : 1f;
            _gazB[2] = _engine; _bosB[2] = _bos;                                   // rakiplerde tek devir yeter; oyuncuda dördü birden
            for (int i = 0; i < 4; i++)
            {
                if (_player && i != 2) { if (_gazB[i] == null) { _gazB[i] = MakeSource("Engine" + i); _bosB[i] = MakeSource("EngineOff" + i); } }
                if (_gazB[i] != null) { Setup(_gazB[i], m.gaz[i], uzay); Setup(_bosB[i], m.bos[i], uzay); }
            }
        }

        /// <summary>Sınıfın ses karakteri (perde çarpanı).</summary>
        public void SetClassPitch(float pitch) => _classPitch = Mathf.Clamp(pitch, 0.5f, 1.6f);

        AudioSource MakeSource(string name)
        {
            var go = new GameObject("Audio_" + name);
            go.transform.SetParent(transform, false);
            var a = go.AddComponent<AudioSource>();
            a.loop = true; a.playOnAwake = false; a.dopplerLevel = 1f;
            a.rolloffMode = AudioRolloffMode.Linear; a.minDistance = 8f; a.maxDistance = 110f;
            return a;
        }

        static void Setup(AudioSource a, AudioClip clip, float spatial)
        {
            a.spatialBlend = spatial;
            if (a.clip == clip && a.isPlaying) return;
            a.clip = clip; a.volume = 0f;
            if (clip != null) a.Play();
        }

        AudioSource _sfx;

        void OnGear(int from, int to)
        {
            if (to <= from) { if (_player && _motor.Rpm > 0.55f) Patla(0.35f); return; }
            _shiftDip = 1f;
            KisaKaynak();
            float vol = (_player ? 0.55f : 0.3f) * GameSettings.Sfx;
            _sfx.PlayOneShot(SfxSynth.GearClunk(), vol);
            if (to >= 3) _sfx.PlayOneShot(SfxSynth.TurboBlowOff(), vol * 0.7f);   // düşük viteslerde turbo basıncı yok
        }

        void OnRelease(float k)
        {
            if (k < .04f) return; var b = SesBankasi.I; if (b == null || b.bosal == null) return;
            KisaKaynak(); _sfx.PlayOneShot(b.bosal, (_player ? .30f + .55f * k : .35f * k) * GameSettings.Sfx); if (_player) Haptics.Pulse(.35f + .5f * k);
        }

        void KisaKaynak() { if (_sfx == null) { _sfx = MakeSource("Sfx"); _sfx.loop = false; _sfx.spatialBlend = _player ? 0f : 1f; } }

        /// <summary>Egzoz patlaması.</summary>
        void Patla(float ses)
        {
            var b = SesBankasi.I; var c = b != null ? SesBankasi.Rastgele(b.patlak) : null; if (c == null) return;
            KisaKaynak(); _sfx.PlayOneShot(c, ses * GameSettings.Sfx);
        }

        void OnCollisionEnter(Collision c)
        {
            if (!_player || c.rigidbody != null || Time.time - _sonCarpma < 0.25f) return;   // araç araca temas: RaceAudio
            var b = SesBankasi.I; if (b == null || c.contactCount == 0) return;
            var n = c.GetContact(0).normal; float v = Mathf.Abs(Vector3.Dot(c.relativeVelocity, n)); if (v < 1.5f || n.y > 0.7f) return;
            _sonCarpma = Time.time; KisaKaynak(); _sfx.PlayOneShot(SesBankasi.Kademe(b.carpma, v / 14f), Mathf.Clamp01(0.25f + v / 14f) * GameSettings.Sfx);
        }

        void OnCollisionStay(Collision c) { if (_player && c.rigidbody == null) _surt = 1f; }

        void Update()
        {
            if (_fx == null || _motor == null) return;
            float dt = Time.deltaTime;
            var body = _motor.Body;
            float speed = body != null ? body.linearVelocity.magnitude : 0f;
            float slipAngle = _tel != null ? Mathf.Abs(_tel.SlipAngleDeg) : 0f;
            float maxSlip = 0f; int yerde = 0;

            for (int i = 0; i < 4; i++)
            {
                var w = _motor.Wheels[i];
                WheelHit hit = default;
                bool grounded = w != null && w.GetGroundHit(out hit);
                if (grounded) yerde++;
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
                    float toz = grounded && speed > 5f && Track.TrackLayers.FrictionRatio(hit.collider) < 0.99f ? Mathf.Clamp01(speed / 22f) : 0f;   // gevşek zemin tozutur
                    em.rateOverTime = Mathf.Max(k, toz) * _fx.smokeRate * (VehicleMotor.IsFront(i) ? 0.5f : 1f);
                }

                // Yalnızca arka tekerler iz bırakır (ön teker izleri dağınık ve çirkin görünüyor).
                bool on = !VehicleMotor.IsFront(i) && (_skid[i] != null ? k > SkidOff : k > SkidOn);
                if (_skid[i] != null && !on) { _skidOffTimer[i] += Time.deltaTime; on = _skidOffTimer[i] < SkidOffDelay; }
                else _skidOffTimer[i] = 0f;
                UpdateSkid(i, grounded, hit, on);
            }

            UpdateAudio(dt, maxSlip, speed);
            if (_player) OyuncuSesi(dt, speed, yerde, body);
        }

        /// <summary>Yalnız oyuncunun duyduğu katmanlar: zemin, rüzgâr, sürtme, iniş ve gaz kesince patlama.</summary>
        void OyuncuSesi(float dt, float speed, int yerde, Rigidbody body)
        {
            var b = SesBankasi.I; if (b == null || _zemin == null) return;
            float sfx = GameSettings.Sfx, hiz = Mathf.Clamp(speed / 40f, 0f, 1.3f);
            int gevsek = _tel != null ? _tel.ShoulderWheels + _tel.GroundContactWheels : 0;
            _kenar = Mathf.MoveTowards(_kenar, gevsek / 4f * Mathf.Clamp01(speed / 14f), dt * 6f);   // gevşek kenar: kaba, pürüzlü ses ve titreşim
            _zemin.volume = Mathf.MoveTowards(_zemin.volume, yerde > 0 ? (0.52f * hiz + 0.42f * _kenar) * sfx : 0f, dt * 4f); _zemin.pitch = (0.65f + 0.6f * hiz) * (1f - _kenar * (0.18f + 0.3f * Mathf.PerlinNoise(Time.time * 19f, 0.4f)));
            if (_kenar > 0.15f && Time.time > _kenarTitre) { _kenarTitre = Time.time + 0.11f; Haptics.Pulse(0.12f + 0.22f * _kenar); }
            _ruzgar.volume = Mathf.Min(1f, 0.70f * Mathf.Pow(hiz, 1.5f)) * sfx; _ruzgar.pitch = 0.7f + 0.55f * hiz;
            // fren enerjisi: basınçla açılır, perdesi doluluğu söyler
            float dolu = _motor.Charge; _sarjSes = Mathf.MoveTowards(_sarjSes, _motor.EngineOn ? _motor.BrakePressure * Mathf.Clamp01(speed / 12f) * (.25f + .75f * dolu) : 0f, dt * 6f);
            _sarj.volume = .34f * _sarjSes * sfx; _sarj.pitch = .75f + 1.15f * dolu;
            _surt = Mathf.MoveTowards(_surt, 0f, dt * 8f); _surtme.volume = Mathf.MoveTowards(_surtme.volume, speed > 3f ? 0.5f * _surt * Mathf.Clamp01(speed / 20f) * sfx : 0f, dt * 5f);
            if (yerde == 0) { _hava += dt; if (body != null) _dusus = Mathf.Max(_dusus, -body.linearVelocity.y); }
            else
            {
                if (_hava > 0.22f && _dusus > 1f) { KisaKaynak(); _sfx.PlayOneShot(SesBankasi.Kademe(b.inis, _dusus / 9f), Mathf.Clamp01(0.3f + _dusus / 10f) * sfx); Haptics.Pulse(Mathf.Clamp01(_dusus / 9f)); }
                _hava = 0f; _dusus = 0f;
            }
            bool fren = _motor.Brake; if (fren && !_frendi && _motor.EngineOn && _motor.Rpm > 0.7f && speed > 15f && Random.value < 0.5f) Patla(0.4f); if (fren && !_frendi && speed > 6f) Haptics.Pulse(.22f); _frendi = fren;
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
                bool bekliyor = !_motor.EngineOn && GeriSayim >= 0f && speed < 1f; float gazla = 0f;
                if (bekliyor) { gazla = Mathf.Clamp01(Mathf.PerlinNoise(Time.time * 1.5f, (transform.position.x + transform.position.z) * .37f) * 2.6f - 1.05f) * (.35f + .65f * GeriSayim); rpm = .12f + .62f * gazla; }   // başlamadan gaz ver, bırak
                float devirdi = _devir; _devir = Mathf.MoveTowards(_devir, rpm, dt * (rpm > _devir ? 2.8f : 2.0f));
                if (!_kayitli) _engine.pitch = Mathf.Lerp(_engine.pitch, Mathf.Lerp(_fx.pitchIdle, _fx.pitchMax, rpm) * _classPitch, 1f - Mathf.Exp(-dt * 18f));
                float baseVol = _player ? _fx.playerEngineVolume : _fx.botEngineVolume;
                float load = _motor.EngineOn && !_motor.Brake ? 1f : 0.65f;
                if (_motor.Shifting) load *= 0.6f;
                float ses = baseVol * (1f - 0.35f * _shiftDip) * GameSettings.Sfx;
                if (_bos != null && _kayitli)
                {
                    bool gaz = bekliyor ? gazla > .1f && _devir >= devirdi : _motor.EngineOn && !_motor.Brake && !_motor.Shifting;
                    _gaz = Mathf.MoveTowards(_gaz, gaz ? 1f : 0f, dt * 9f); if (_motor.Releasing) ses *= 1.2f;
                    MotorKaristir(ses * Mathf.Sqrt(_gaz), ses * 0.8f * Mathf.Sqrt(1f - _gaz));
                }
                else _engine.volume = ses * load;
            }
            if (_screech != null && _screech.clip != null)
            {
                float target = maxSlip > 0.15f && speed > 5f ? _fx.screechVolume * Mathf.Clamp01(maxSlip) * (_player ? 1f : 0.7f) * GameSettings.Sfx : 0f;
                _screech.volume = Mathf.MoveTowards(_screech.volume, target, dt * 3f);
            }
        }

        /// <summary>Devire en yakın iki kayıt eşit güçle karışır; her biri kendi devrinden devire çekilir. Tek kaydı olan rakipte yalnız perde değişir.</summary>
        void MotorKaristir(float gaz, float bos)
        {
            var B = SesBankasi.Bantlar; float x = Mathf.Lerp(.13f, 1.02f, _devir) * (_motor.Releasing ? 1.03f : 1f); int k = 0; while (k < 2 && x > B[k + 1]) k++;
            float u = Mathf.Clamp01(Mathf.Log(x / B[k]) / Mathf.Log(B[k + 1] / B[k]));
            for (int i = 0; i < 4; i++)
            {
                if (_gazB[i] == null) continue;
                float w = !_player ? 1f : i == k ? Mathf.Cos(u * Mathf.PI * .5f) : i == k + 1 ? Mathf.Sin(u * Mathf.PI * .5f) : 0f, p = Mathf.Clamp(x / B[i], .3f, 2.4f);
                _gazB[i].volume = gaz * w; _bosB[i].volume = bos * w; _gazB[i].pitch = _bosB[i].pitch = p;
            }
        }

        /// <summary>Araba yeni yerine kondu (tekrar deneme, yeniden doğma): önceki yerin izi, havada kalışı ve sürtmesi taşınmaz.</summary>
        void OnPlaced()
        {
            for (int i = 0; i < 4; i++) { if (_skid[i] != null) { _skid[i].emitting = false; _skid[i] = null; } _skidOffTimer[i] = 0f; }
            _hava = _dusus = _surt = 0f; _frendi = false;
        }

        void OnDestroy()
        {
            if (_motor != null) { _motor.GearChanged -= OnGear; _motor.ReleaseStarted -= OnRelease; _motor.Placed -= OnPlaced; }
            while (_segments.Count > 0) { var g = _segments.Dequeue(); if (g != null) Destroy(g); }
        }
    }
}
