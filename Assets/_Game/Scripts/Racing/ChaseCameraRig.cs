using UnityEngine;
using ApexBrake.Track;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Oyuncunun canlı takip kamerası: düzlükte alçak ve geniş durur, frende yükselip virajı gösterir, virajın içine bakar ve yanal
    /// ivmeyle hafifçe yatar; fren enerjisi boşalınca geride kalıp genişler. Kayarken viraj dışına hafifçe kayar; havadayken hafif
    /// yukarı kalkar; temas ve sert inişte kısa sarsıntı; oyuncu oyun dışı kalınca takibi bırakıp durur, araca bakar ve
    /// yakınlaşır; bitişte aracın yanına doğru döner. Yalnızca sunumdur, yarışın sonucunu etkilemez.
    /// Kamera yönü aracın hız yönünü (burnunu değil) izler: kayan araç kadrajda yan döner, drift görünür.
    /// </summary>
    [DefaultExecutionOrder(100)]
    [RequireComponent(typeof(Camera))]
    public sealed class ChaseCameraRig : MonoBehaviour
    {
        public RaceManager race;

        [Header("Hiz")]
        public Vector3 slowOffset = new Vector3(0f, 1.95f, -6.7f);   // hız 0; araç kökü yoldan ~0,45 m yukarıda
        public Vector3 fastOffset = new Vector3(0f, 1.6f, -6.4f);   // hız fastSpeed
        [Tooltip("Geri sayımda kamera aracın ön yanından başlar, yanından geçer ve arkasına yerleşir (x: gridin boş yanına)")]
        public Vector3 introFrom = new Vector3(4.2f, 1.0f, 7.5f), introSide = new Vector3(7.5f, 2.9f, -2f);
        public float fastSpeed = 38f;                               // m/s
        public float fovSlow = 60f;
        public float fovFast = 86f;
        public float lookHeight = 1.05f;                            // aracın üstünde bakılan nokta
        public float lookAhead = 10f;                                // bakış noktası aracın bu kadar önünde
        public float lookAheadPerSpeed = 0.06f;                     // hızla biraz daha öne kayar (m / (m/s))

        [Header("Fren")]
        [Tooltip("Tam frende ofsete eklenir: kamera yükselir, viraj görünür")]
        public Vector3 brakeOffset = new Vector3(0f, 2.7f, -0.5f);
        public float brakeFov = -10f, brakeLookHeight = -0.85f;
        [Tooltip("Yükselme ve geri alçalma süresi (sn)")]
        public float riseTime = 0.3f, fallTime = 0.75f;
        [Tooltip("Fren bu kadar basılı kalınca kamera tam yükselir (sn): kısa dokunuşta yerinde kalır; bırakınca pay iki kat hızlı biter")]
        public float holdForRise = 0.65f;
        [Range(0f, 1f), Tooltip("Fren yokken, yaklaşan viraj için yükselme payı")]
        public float cornerRise = 0.35f;
        public float cornerSeconds = 2.2f;

        [Header("Viraj")]
        [Range(0f, 1f), Tooltip("Bakış noktasının yolun kıvrımına kayma payı")]
        public float pathLook = 0.45f;
        public float pathAheadMin = 14f, pathAheadPerSpeed = 0.35f;
        [Tooltip("Yanal ivmenin 1 g'sinde yatma (derece)")]
        public float rollPerG = 2.8f;

        [Header("Enerji boşalması")]
        public float releaseFov = 6f, releaseBack = 0.6f;
        [Tooltip("İtiş sürerken kadrajın açılma, bitince toplanma süresi (sn): anlık sıçrama yok")]
        public float releaseIn = 0.4f, releaseOut = 0.7f;

        [Header("Kayma")]
        public float slideShiftMax = 1.4f;                          // m; viraj dışına
        public float slideDutchMax = 4f;                            // derece
        public float slipForFullEffect = 20f;                       // derece

        [Header("Havada")]
        public float airLift = 0.8f;                                // m

        [Header("Sarsinti")]
        [Tooltip("Sarsıntı gücü saniyede bu kadar söner; şiddeti gücün karesidir")]
        public float shakeDecay = 1.7f;
        public float shakeAmplitude = 0.24f, shakeDegrees = 1.6f;   // en çok (m, derece)
        public float hardLandingSpeed = 5f;                         // m/s düşey hızla inince sarsıntı (yalnızca sunum)
        [Tooltip("Yüksek hızda sürekli hafif titreme (m, tam hızda); rumbleFrom oranının altında yok")]
        public float rumbleAmplitude = 0.04f;
        [Range(0f, 1f)] public float rumbleFrom = 0.45f;
        [Tooltip("Yukarı viteste güç geri gelince FOV itmesi (derece), sönme ve yumuşatma süresi (sn)")]
        public float shiftFovKick = 2f, shiftKickDecay = 0.5f, shiftSmooth = 0.16f;

        [Header("Eleme")]
        public float outStopTime = 0.7f;
        public float outFov = -14f;

        [Header("Bitis")]
        public Vector3 finishOffset = new Vector3(5.5f, 2.6f, -5.5f);
        public float finishTime = 1.6f;

        [Header("Yumusatma (sn)")]
        public float positionSmooth = 0.14f;
        [Range(0f, 1f)] public float lagCompensation = 0.85f;
        [Range(0f, 1f), Tooltip("Yana hareketin telafisi: düşükken araba çizgi değiştirince kadrajda gerçekten yana gider")]
        public float sideCompensation = 0f;
        public float yawSmooth = 0.32f;
        public float offsetSmooth = 0.4f;
        public float fovSmooth = 0.35f;
        public float slideSmooth = 0.45f;
        public float minRoadClearance = 1.05f;

        Camera _cam;
        RaceManager _subscribed;
        RacerEntry _player;

        Vector3 _offset, _offsetVel;
        float _fov, _fovVel, _shift, _shiftVel, _dutch, _dutchVel, _lift, _liftVel;
        float _yaw, _yawVel;
        Vector3 _pos, _posVel;
        bool _snap = true;
        float _trauma, _sars, _hold, _rise, _riseVel, _release, _releaseVel, _roll, _rollVel, _look, _lookVel; float _edge;
        /// <summary>Sakin kamera (Ayarlar): yatma, sarsıntı ve görüş açısı değişimi küçülür.</summary>
        public static bool Sakin => GameSettings.CalmOn;
        /// <summary>Kameranın yükselme miktarı (0..1).</summary>
        public float Rise => _rise;
        bool _wasAir;
        float _minAirVy;

        bool _out; float _outTime; Vector3 _outVel; float _outFovBase;
        bool _finished; float _finishStart; Vector3 _finishFrom, _offNow, _lookNow;

        // Ölçüm (doğrulama için)
        public Vector3 CurrentOffset => _finished ? _offset : _offset + new Vector3(_shift, _lift, 0f);
        public float CurrentFov => _fov;
        public float CurrentDutch => _dutch;
        public bool IsOutView => _out;
        public bool IsFinishView => _finished;

        void Awake() { _cam = GetComponent<Camera>(); }
        void OnEnable() { Subscribe(); _snap = true; }

        void OnDisable()
        {
            if (_subscribed == null) return;
            _subscribed.Restarted -= OnRestarted;
            _subscribed.RacerOut -= OnOut;
            _subscribed.RacerFinished -= OnFinished;
            _subscribed.RacerContact -= OnContact;
            _subscribed = null;
        }

        void Subscribe()
        {
            if (race == null || _subscribed == race) return;
            OnDisable();
            race.Restarted += OnRestarted;
            race.RacerOut += OnOut;
            race.RacerFinished += OnFinished;
            race.RacerContact += OnContact;
            _subscribed = race;
        }

        void OnRestarted() { _snap = true; _out = false; _finished = false; _trauma = 0f; }

        void OnOut(int i, OutReason r)
        {
            if (i != RaceManager.PlayerIndex || _out || _player == null) return;
            _out = true; _outTime = Time.time; _outVel = _posVel; _outFovBase = _fov;
        }

        void OnFinished(int i)
        {
            if (i != RaceManager.PlayerIndex) return;
            _finished = true; _finishStart = Time.time; _finishFrom = _offNow;
        }

        void OnContact(int a, int b, float v)
        {
            if (a != RaceManager.PlayerIndex && b != RaceManager.PlayerIndex) return;
            Shake(Mathf.Clamp01(v / 8f) * 0.8f + 0.3f);
        }

        /// <summary>Sarsıntı ekler (0..1).</summary>
        public void Shake(float scale) => _trauma = Mathf.Min(1f, _trauma + scale);

        VehicleMotor _gearMotor;
        float _fovKick, _kick, _kickVel;

        void OnGear(int from, int to) { if (to > from) _fovKick = shiftFovKick; }

        void LateUpdate()
        {
            Subscribe();
            if (race == null || race.Racers.Count == 0) return;
            _player = race.Player;
            if (_player.Motor != _gearMotor)
            {
                if (_gearMotor != null) _gearMotor.GearChanged -= OnGear;
                _gearMotor = _player.Motor;
                if (_gearMotor != null) _gearMotor.GearChanged += OnGear;
            }
            var motor = _player.Motor; var tel = _player.Telemetry;
            if (motor == null) return;
            float dt = Mathf.Max(Time.deltaTime, 1e-4f);
            var t = motor.transform;                       // interpolasyonlu gövde
            Vector3 v = motor.Body.linearVelocity;
            Vector3 flatV = new Vector3(v.x, 0f, v.z);
            float speed = flatV.magnitude;
            bool racing = race.State != RaceState.Countdown;
            bool braking = racing && motor.Brake && motor.EngineOn && !_player.Finished;

            if (_snap) { ResetTo(t, speed); }

            // Yön: hız yönü (yavaşken burun); dünya yukarısı korunur.
            Vector3 fwd = t.forward; fwd.y = 0f;
            Vector3 dir = speed > 4f ? flatV : fwd;
            if (dir.sqrMagnitude < 1e-4f) dir = Vector3.forward;
            float yawWant = Mathf.Atan2(dir.x, dir.z) * Mathf.Rad2Deg;
            if (!_out) _yaw = Mathf.SmoothDampAngle(_yaw, yawWant, ref _yawVel, yawSmooth, Mathf.Infinity, dt);

            float calm = Sakin ? 0.35f : 1f, calmRise = Sakin ? 0.5f : 1f;
            // Yükselme: fren ne kadar uzun basılı kalırsa o kadar; fren yokken yaklaşan viraj için bir kısmı
            _hold = Mathf.MoveTowards(_hold, braking ? 1f : 0f, dt / Mathf.Max(0.01f, holdForRise) * (braking ? 1f : 2f));
            float press = _hold * _hold * (3f - 2f * _hold), near = racing && !_out && !_finished ? CornerNear(speed) * cornerRise : 0f;
            float riseWant = Mathf.Max(press, near);
            _rise = Mathf.SmoothDamp(_rise, riseWant, ref _riseVel, riseWant > _rise ? riseTime : fallTime, Mathf.Infinity, dt);
            // Enerji itişi: kadraj itiş boyunca açık kalır, bitince toplanır. Fren alçalmasıyla aynı yönde akar, ileri geri vurmaz.
            float push = racing && motor.Releasing && !_out && !_finished ? .35f + .65f * motor.ReleaseStrength : 0f;
            _release = Mathf.SmoothDamp(_release, push, ref _releaseVel, push > _release ? releaseIn : releaseOut, Mathf.Infinity, dt);
            float burst = _release * calm;

            float sp = Mathf.Clamp01(speed / Mathf.Max(fastSpeed, 0.01f));
            Vector3 offWant = Vector3.Lerp(slowOffset, fastOffset, sp * sp * (3f - 2f * sp) * 0.5f + sp * 0.5f);
            _offset = Vector3.SmoothDamp(_offset, offWant, ref _offsetVel, offsetSmooth, Mathf.Infinity, dt);

            float slip = tel != null && racing && !_out ? tel.SlipAngleDeg : 0f;
            float s = tel != null && tel.IsSliding ? Mathf.Clamp(slip / slipForFullEffect, -1f, 1f) : 0f;
            // SlipAngle + = hız burnun sağında → araç sola dönüyor, viraj dışı sağ; kamera dışa (hız tarafına) kayar.
            _shift = Mathf.SmoothDamp(_shift, s * slideShiftMax, ref _shiftVel, slideSmooth, Mathf.Infinity, dt);
            _dutch = Mathf.SmoothDamp(_dutch, -s * slideDutchMax, ref _dutchVel, slideSmooth, Mathf.Infinity, dt);
            float g = tel != null && racing && !_out && !_finished ? Mathf.Clamp(tel.LateralAccel / 9.81f, -1.3f, 1.3f) : 0f;
            _roll = Mathf.SmoothDamp(_roll, -g * rollPerG * calm, ref _rollVel, 0.28f, Mathf.Infinity, dt);
            bool air = tel != null && tel.IsAirborne;
            _lift = Mathf.SmoothDamp(_lift, air ? airLift : 0f, ref _liftVel, 0.35f, Mathf.Infinity, dt);

            // Sert iniş sarsıntısı
            if (air) _minAirVy = Mathf.Min(_minAirVy, v.y);
            if (_wasAir && !air && tel.GroundedWheels > 0)
            {
                if (-_minAirVy >= hardLandingSpeed) Shake(Mathf.Clamp01(-_minAirVy / 12f) + 0.2f);
                _minAirVy = 0f;
            }
            if (!air && tel != null && tel.GroundedWheels > 0) _minAirVy = 0f;
            _wasAir = air;

            float fovWant = Mathf.Lerp(fovSlow, Sakin ? Mathf.Lerp(fovSlow, fovFast, 0.6f) : fovFast, sp) + brakeFov * _rise * sp * calm;
            _fovKick = Mathf.MoveTowards(_fovKick, 0f, shiftFovKick / Mathf.Max(shiftKickDecay, 0.01f) * dt);
            _kick = Mathf.SmoothDamp(_kick, _fovKick, ref _kickVel, shiftSmooth, Mathf.Infinity, dt);
            if (_out) fovWant = _outFovBase + outFov * Mathf.Clamp01((Time.time - _outTime) / 2.5f);
            _fov = Mathf.SmoothDamp(_fov, fovWant, ref _fovVel, fovSmooth, Mathf.Infinity, dt);

            var yawRot = Quaternion.Euler(0f, _yaw, 0f);
            Vector3 carPos = t.position;
            float reach = lookAhead + Mathf.Min(speed * lookAheadPerSpeed, 3f);
            float lookUp = lookHeight + brakeLookHeight * _rise * calmRise;
            Vector3 lookAt = carPos + Vector3.up * lookUp + yawRot * Vector3.forward * reach;
            if (racing && !_out && !_finished && race.track != null && race.track.Path != null)
            {
                // Virajın içine bakış: yolun ilerideki noktasına doğru, arabanın çizgisi korunarak
                var path = race.track.Path; float ahead = pathAheadMin + pathAheadPerSpeed * speed;
                float end = path.TotalLength - 0.1f, at = _player.Distance + ahead;
                Vector3 p = path.PointAt(Mathf.Min(at, end), _player.Lateral * 0.7f) - carPos; if (at > end) p += path.ForwardAt(end) * (at - end); p.y = 0f;   // bitişten sonrası düz uzar
                float bend = Vector3.SignedAngle(yawRot * Vector3.forward, p, Vector3.up);
                _look = Mathf.SmoothDamp(_look, Mathf.Clamp(bend, -35f, 35f) * pathLook, ref _lookVel, 0.25f, Mathf.Infinity, dt);
                lookAt = carPos + Vector3.up * lookUp + Quaternion.Euler(0f, _look, 0f) * (yawRot * Vector3.forward) * reach;
            }

            if (_out)
            {
                // Takibi bırak: elendiği andaki hızla süzülüp dur; araca bak.
                float k = Mathf.Clamp01((Time.time - _outTime) / Mathf.Max(outStopTime, 0.01f));
                _pos += _outVel * (1f - k) * dt;
                _posVel = Vector3.zero;
                lookAt = motor.Body.worldCenterOfMass;
            }
            else
            {
                Vector3 off;
                if (_finished)
                {
                    float k = Mathf.Clamp01((Time.time - _finishStart) / Mathf.Max(finishTime, 0.01f));
                    k = k * k * (3f - 2f * k);
                    off = Vector3.Lerp(_finishFrom, finishOffset, k);
                    lookAt = Vector3.Lerp(carPos + _lookNow, carPos + Vector3.up * lookHeight, k);
                }
                else off = _offset + new Vector3(_shift, _lift, 0f) + brakeOffset * (_rise * calmRise) + new Vector3(0f, 0f, -releaseBack * burst);
                if (!_finished) { _offNow = off; _lookNow = lookAt - carPos; }
                if (race.State == RaceState.Countdown)
                {
                    float u = Yumusak(.05f, .82f, 1f - race.CountdownRemaining / RaceManager.CountdownSeconds), yan = _player.Lateral > 0f ? -1f : 1f;
                    Vector3 a = new Vector3(introFrom.x * yan, introFrom.y, introFrom.z), m = new Vector3(introSide.x * yan, introSide.y, introSide.z);
                    off = Vector3.Lerp(Vector3.Lerp(a, m, u), Vector3.Lerp(m, off, u), u);
                    lookAt = Vector3.Lerp(carPos + Vector3.up * .45f, lookAt, Yumusak(.62f, 1f, u));
                    _pos = carPos + yawRot * off; _posVel = Vector3.zero;
                }
                // SmoothDamp sabit hızda v × süre kadar geride kalır; çoğunu telafi et: araç kadrajda hep aynı büyüklükte, hızlanınca biraz uzaklaşır
                // Yana hareket telafi edilmez: çizgi değiştiren araba kadrajda yana gider, kamera arkasından gelir.
                Vector3 right = yawRot * Vector3.right; float vs = Vector3.Dot(v, right);
                Vector3 want = carPos + yawRot * off + (_finished ? Vector3.zero : (v - right * vs) * (positionSmooth * lagCompensation) + right * (vs * positionSmooth * Mathf.Lerp(-0.6f, 1f, sideCompensation)));
                _pos = Vector3.SmoothDamp(_pos, want, ref _posVel, positionSmooth, Mathf.Infinity, dt);
            }

            // Yol yüzeyine gömülme: kamera altındaki yüzeyin en az minRoadClearance üstünde kalır.
            if (Physics.Raycast(_pos + Vector3.up * 30f, Vector3.down, out var hit, 60f, TrackLayers.SurfaceMask, QueryTriggerInteraction.Ignore))
                if (_pos.y < hit.point.y + minRoadClearance) _pos.y = hit.point.y + minRoadClearance;

            // Sarsıntı: güç biriktikçe karesiyle büyür, düzensiz gürültüyle sallar
            Vector3 shake = Vector3.zero; float shakeRoll = 0f, shakePitch = 0f;
            _trauma = Mathf.MoveTowards(_trauma, 0f, shakeDecay * dt);
            _sars = Mathf.MoveTowards(_sars, _trauma * _trauma, 9f * dt);   // birkaç karede büyür: vuruş hissedilir, kadraj zıplamaz
            if (_sars > 0f)
            {
                float k = _sars * calm, tn = Time.time * 22f;
                shake = new Vector3(Mathf.PerlinNoise(tn, 3.1f) - .5f, Mathf.PerlinNoise(5.7f, tn) - .5f, 0f) * (2f * shakeAmplitude * k);
                shakeRoll = (Mathf.PerlinNoise(tn, 9.4f) - .5f) * 2f * shakeDegrees * k; shakePitch = (Mathf.PerlinNoise(12.8f, tn) - .5f) * 2f * shakeDegrees * .7f * k;
            }

            // Hız titremesi: hız arttıkça yol yüzeyinden gelen ince, düzensiz titreşim (yalnızca sunum).
            if (racing && !_out && !_finished && rumbleAmplitude > 0f)
            {
                float rk = Mathf.Clamp01((sp - rumbleFrom) / Mathf.Max(1f - rumbleFrom, 0.01f));
                if (rk > 0f)
                {
                    float tt = Time.time * 14f;
                    shake += new Vector3(Mathf.PerlinNoise(tt, 0.3f) - 0.5f, Mathf.PerlinNoise(0.7f, tt) - 0.5f, 0f) * (2f * rumbleAmplitude * rk * rk * calm);
                }
            }

            // Gevşek kenar: tekerler çakıla, kuma, kara basınca kamera da sarsılır.
            if (racing && !_out && !_finished && tel != null)
            {
                float kk = tel.ShoulderWheels / 4f * Mathf.Clamp01(sp * 2.2f); _edge = Mathf.MoveTowards(_edge, kk, dt * 6f);
                if (_edge > 0.01f) { float te = Time.time * 27f; shake += new Vector3(Mathf.PerlinNoise(te, 6.2f) - .5f, Mathf.PerlinNoise(8.3f, te) - .5f, 0f) * (0.17f * _edge * calm); }
            }

            var rot = Quaternion.LookRotation(lookAt - _pos, Vector3.up) * Quaternion.Euler(shakePitch, 0f, _dutch * calm + _roll + shakeRoll);
            transform.SetPositionAndRotation(_pos + rot * shake, rot);
            _cam.fieldOfView = _fov + _kick * calm + releaseFov * burst;
        }

        /// <summary>Önümüzdeki cornerSeconds içinde viraj ne kadar yakın ve keskin (0..1).</summary>
        float CornerNear(float speed)
        {
            var path = race.track != null ? race.track.Path : null; if (path == null) return 0f;
            float best = 0f, reach = Mathf.Max(20f, speed * cornerSeconds);
            for (int i = 0; i <= 8; i++)
            {
                float d = reach * i / 8f, s = _player.Distance + d; if (s >= path.TotalLength) break;
                float need = Mathf.Abs(path.CurvatureAt(s)) * speed * speed / 11f;          // virajın bu hızdaki tutunma isteği
                best = Mathf.Max(best, Mathf.Clamp01(need - .35f) * (1f - .75f * i / 8f));
            }
            return best;
        }

        static float Yumusak(float a, float b, float x) { x = Mathf.Clamp01((x - a) / (b - a)); return x * x * (3f - 2f * x); }

        void ResetTo(Transform t, float speed)
        {
            _snap = false;
            Vector3 fwd = t.forward; fwd.y = 0f;
            if (fwd.sqrMagnitude < 1e-4f) fwd = Vector3.forward;
            _yaw = Mathf.Atan2(fwd.x, fwd.z) * Mathf.Rad2Deg; _yawVel = 0f;
            _offset = slowOffset; _offsetVel = Vector3.zero;
            _fov = fovSlow; _fovVel = 0f;
            _shift = _shiftVel = _dutch = _dutchVel = _lift = _liftVel = 0f;
            _rise = _riseVel = _release = _releaseVel = _fovKick = _kick = _kickVel = _roll = _rollVel = _look = _lookVel = _trauma = _sars = _hold = 0f;
            _pos = t.position + Quaternion.Euler(0f, _yaw, 0f) * _offset; _posVel = Vector3.zero;
            _wasAir = false; _minAirVy = 0f;
        }
    }
}
