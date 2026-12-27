using UnityEngine;
using ApexBrake.Game;
using ApexBrake.Track;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Fizik araç: Rigidbody + 4 WheelCollider. Gaz/fren torku, direksiyon açısı, hava direnci, aşağı bastırma,
    /// viraj denge çubuğu ve yerçekimi çarpanı kuvvet olarak uygulanır. Hiçbir yerde hız/konum/dönüş yazılmaz
    /// (yalnızca PlaceAt: start dizilimi ve yeniden doğma).
    /// </summary>
    [DefaultExecutionOrder(0)]
    [RequireComponent(typeof(Rigidbody))]
    public sealed class VehicleMotor : MonoBehaviour
    {
        public VehicleConfig config;

        /// <summary>Tek sürüş girdisi; false = tam gaz.</summary>
        public bool Brake { get; set; }
        /// <summary>Fren hattındaki basınç (0..1): pedala basınca ≈ 0,1 sn'de dolar.</summary>
        public float BrakePressure { get; private set; }
        /// <summary>Frenle geri kazanılmış, henüz harcanmamış enerji (J) ve deponun doluluğu (0..1).</summary>
        public float Energy { get; private set; }
        public float Charge => config != null && config.energyCapacity > 0f ? Mathf.Clamp01(Energy / Capacity) : 0f;
        float Capacity => config.energyCapacity * Upgrades.EnergyFactor;
        /// <summary>Biriken enerji şu an itiş olarak harcanıyor.</summary>
        public bool Releasing { get; private set; }
        /// <summary>Son boşalmanın başındaki enerji payı (0..1); ses ve kamera şiddeti için.</summary>
        public float ReleaseStrength { get; private set; }
        public event System.Action<float> ReleaseStarted;

        /// <summary>false: araç frenle yerinde tutulur (geri sayım, oyun dışı).</summary>
        public bool EngineOn { get; set; }
        /// <summary>−1..+1; LineDriver yazar.</summary>
        public float SteerInput { get; set; }

        public Rigidbody Body { get; private set; }
        /// <summary>PlaceAt sonrası (start dizilimi / yeniden doğma): izdüşüm ve telemetri sıfırlansın.</summary>
        public event System.Action Placed;
        public VehicleUpgrades Upgrades { get; private set; } = VehicleUpgrades.Base;

        // 0 FL, 1 FR, 2 RL, 3 RR
        [SerializeField] WheelCollider[] wheels = new WheelCollider[4];
        [SerializeField] Transform[] wheelVisuals = new Transform[4];

        public WheelCollider[] Wheels => wheels;
        public float SteerAngle { get; private set; }
        public float DriveForce { get; private set; }       // son adımda istenen toplam itiş (N), ölçüm için

        public static bool IsFront(int i) => i < 2;

        /// <summary>Rüzgar arkası (0..1; yarış yöneticisi yazar): öndeki aracın arkasında hava direnci en çok yarıya iner ve azami hız %8'e kadar artar.</summary>
        public float DraftFactor { get; set; }
        public const float MaxDraftReduction = 0.5f;
        /// <summary>Tam rüzgar arkasında azami hıza eklenen pay (hava direnci azalınca daha yükseğe çıkabilme).</summary>
        public const float DraftTopSpeed = 0.08f;

        /// <summary>Vites kutusu (null = vitessiz, eski pürüzsüz çekiş). Yarış sınıfı atar.</summary>
        public Gearbox Gearbox { get; private set; }
        public int Gear => Gearbox != null ? Gearbox.Gear : 1;
        /// <summary>Normalize motor devri (rölanti … 1); vitessizde hız oranı.</summary>
        public float Rpm { get; private set; }
        public bool Shifting => Gearbox != null && Gearbox.Shifting;
        /// <summary>(eski, yeni vites).</summary>
        public event System.Action<int, int> GearChanged;
        /// <summary>Son adımda kaç teker yerdeydi.</summary>
        public int GroundedWheels { get; private set; }
        /// <summary>Gerçek kayma ile drift sürüyor mu (bkz. UpdateDrift; yalnızca ölçüm).</summary>
        public bool Drifting { get; private set; }
        /// <summary>Fiziksel kayma açısı (derece; + = hız burnun sağında).</summary>
        public float DriftAngle { get; private set; }
        public event System.Action<bool> DriftChanged;

        public void SetGearbox(GearboxSpec spec)
        {
            if (Gearbox != null) Gearbox.Shifted -= OnShifted;
            Gearbox = spec != null ? new Gearbox(spec.Clone()) : null;
            if (Gearbox != null) Gearbox.Shifted += OnShifted;
        }

        void OnShifted(int from, int to) => GearChanged?.Invoke(from, to);

        /// <summary>Geçiş süresi çarpanı: güçlü (yükseltilmiş) araç daha hızlı vites atar.</summary>
        public float ShiftTimeScale => Mathf.Clamp(Mathf.Pow(Mathf.Max(0.01f, Upgrades.Engine * Upgrades.TopSpeed), -1.2f), 0.35f, 1.2f);

        void Awake()
        {
            Body = GetComponent<Rigidbody>();
            ConfigureBody();
        }

        /// <summary>Gövde türünün fiziği (ağırlık merkezi, çekiş payı, hava, yay); null = config'teki değerler.</summary>
        public Game.CarBody Chassis { get; private set; }
        public void SetBody(Game.CarBody b) { Chassis = b; ConfigureBody(); }
        /// <summary>Hava direnci ve bastırma: frende kanat kalktıkça artar.</summary>
        float Drag => Chassis == null ? config.dragCoefficient : Chassis.Drag + Chassis.WingDrag * BrakePressure;
        float Downforce => Chassis == null ? config.downforceCoefficient : Chassis.Downforce + Chassis.WingLoad * BrakePressure;
        /// <summary>Yüksek arabalar frende ve virajda arkasını hafifletir; gerçekte olduğu gibi arka lastikleri bunu karşılayacak kadar geniştir.</summary>
        float RearTire => Chassis == null ? 1f : 1f + 0.7f * Mathf.Max(0f, Chassis.ComHeight - 0.46f);
        float RearShare => Chassis == null ? config.rearDriveShare : Chassis.RearShare;

        public void Apply(VehicleUpgrades u)
        {
            Upgrades = u;
            ApplyFriction();
        }

        /// <summary>Kütle, ağırlık merkezi, süspansiyon ve lastik değerlerini config'ten uygular.</summary>
        public void ConfigureBody()
        {
            if (Body == null) Body = GetComponent<Rigidbody>();
            if (config == null) return;
            Body.mass = config.mass;
            Body.interpolation = RigidbodyInterpolation.Interpolate;
            Body.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic;
            Body.linearDamping = 0f;
            Body.angularDamping = 0.05f;
            float yay = Chassis == null ? 1f : Chassis.Spring;
            Body.centerOfMass = new Vector3(0f, Chassis == null ? config.centerOfMassHeight : Chassis.ComHeight, Chassis == null ? config.centerOfMassForward : Chassis.ComForward);
            foreach (var w in wheels)
            {
                if (w == null) continue;
                w.mass = config.wheelMass;
                w.radius = config.wheelRadius;
                w.suspensionDistance = config.suspensionDistance;
                w.forceAppPointDistance = 0f;
                w.suspensionSpring = new JointSpring { spring = config.spring * yay, damper = config.damper * Mathf.Sqrt(yay), targetPosition = config.targetPosition };
                w.wheelDampingRate = 0.25f;
            }
            if (wheels[0] != null) wheels[0].ConfigureVehicleSubsteps(5f, 12, 15);
            ApplyFriction();
        }

        /// <summary>
        /// Gövde çarpışma kutusunu giyilen arabanın enine ve boyuna uydurur (arabalar görünen yerlerinden değsin). Atalet ilk
        /// kurulumdaki değerinde kilitlenir: arabanın sürüşü modelin ölçüsüne bağlı değildir.
        /// </summary>
        public void FitBody(float width, float length)
        {
            var t = transform.Find("Body"); if (t == null || config == null) return;
            if (Body.automaticInertiaTensor) { var i = Body.inertiaTensor; var r = Body.inertiaTensorRotation; Body.inertiaTensor = i; Body.inertiaTensorRotation = r; }
            t.localScale = new Vector3(width, config.bodySize.y, length);
        }

        void ApplyFriction()
        {
            if (config == null) return;
            for (int i = 0; i < 4; i++) SetFriction(i, 1f);
        }

        void SetFriction(int i, float surface, float forwardScale = 1f, float sideScale = 1f)
        {
            var w = wheels[i];
            if (w == null) return;
            float tire = Upgrades.Tire * surface;
            w.forwardFriction = new WheelFrictionCurve
            {
                extremumSlip = config.fwdExtremumSlip, extremumValue = config.fwdExtremumValue,
                asymptoteSlip = config.fwdAsymptoteSlip, asymptoteValue = config.fwdAsymptoteValue,
                stiffness = config.fwdStiffness * tire * forwardScale,
            };
            w.sidewaysFriction = new WheelFrictionCurve
            {
                extremumSlip = config.sideExtremumSlip, extremumValue = config.sideExtremumValue,
                asymptoteSlip = config.sideAsymptoteSlip, asymptoteValue = config.sideAsymptoteValue,
                stiffness = (IsFront(i) ? config.frontSideStiffness : config.rearSideStiffness * RearTire) * tire * sideScale,
            };
        }

        /// <summary>Start dizilimi ve yeniden doğma için: aracı duran halde verilen yol noktasına (teker temas düzlemi) koyar.</summary>
        public void PlaceAt(Vector3 roadPoint, Quaternion rotation)
        {
            if (Body == null) Body = GetComponent<Rigidbody>();
            Vector3 p = roadPoint + rotation * Vector3.up * 0.02f;
            Body.linearVelocity = Vector3.zero;
            Body.angularVelocity = Vector3.zero;
            transform.SetPositionAndRotation(p, rotation);
            Body.position = p;
            Body.rotation = rotation;
            SteerAngle = 0f;
            Gearbox?.Reset();
            BrakePressure = 0f; Energy = 0f; Releasing = false; _keKnown = false; _brakeWork = 0f;
            SetDrift(false);
            foreach (var w in wheels) if (w != null) { w.steerAngle = 0f; w.motorTorque = 0f; w.brakeTorque = config != null ? config.holdBrakeTorque : 0f; }
            Physics.SyncTransforms();
            Body.WakeUp();
            Placed?.Invoke();
        }

        void FixedUpdate()
        {
            if (config == null) return;
            var rb = Body;
            float dt = Time.fixedDeltaTime;

            UpdateDrift(rb, dt);
            BrakePressure = Mathf.MoveTowards(BrakePressure, Brake && EngineOn ? 1f : 0f, dt / Mathf.Max(0.001f, Brake ? config.brakeRise : config.brakeFall));
            Recover(rb, dt);

            // Yüzey sürtünmesi: her tekerin değdiği malzemenin sürtünme oranı (WheelCollider malzemeyi kendisi okumaz).
            for (int i = 0; i < 4; i++)
            {
                float surface = 1f, ileri = 1f, yan = 1f;
                if (wheels[i].GetGroundHit(out var hit)) { surface = TrackLayers.FrictionRatio(hit.collider); if (EngineOn && BrakePressure > 0f) ShareGrip(hit, out ileri, out yan); }
                _surface[i] = surface;
                SetFriction(i, surface, ileri, yan);
            }

            // Direksiyon: açı ve dönüş hızı sınırlı; driftte kayma açısı kadar otomatik kontra direksiyon.
            float targetSteer = Mathf.Clamp(SteerInput, -1f, 1f) * config.maxSteerAngle;
            SteerAngle = Mathf.MoveTowards(SteerAngle, targetSteer, config.steerRate * dt);
            wheels[0].steerAngle = SteerAngle;
            wheels[1].steerAngle = SteerAngle;

            // Gaz / fren
            float vWheel = DrivenWheelSpeed();
            float top = config.topSpeed * Upgrades.TopSpeed * (1f + DraftTopSpeed * Mathf.Clamp01(DraftFactor));
            float x = Mathf.Clamp01(Mathf.Abs(vWheel) / Mathf.Max(top, 0.1f));
            float force = config.engineForce * Upgrades.Engine * Mathf.Max(0f, 1f - Mathf.Pow(x, config.torqueCurveExponent));
            bool drive = EngineOn && !Brake;
            if (Gearbox != null)
            {
                // Vites seçimi: teker hızı ile gövdenin ileri hızının büyüğü. Havada ya da inişte serbest dönen tekerler yavaşlayınca
                // vites düşmez; patinajda (teker gövdeden hızlı) devir yükselir.
                float vBody = Vector3.Dot(rb.linearVelocity, transform.forward);
                float speedFrac = Mathf.Max(0f, Mathf.Max(vWheel, vBody)) / Mathf.Max(top, 0.1f);
                force *= (float)Gearbox.Step(speedFrac, drive, dt, ShiftTimeScale);
                Rpm = (float)Gearbox.Rpm;
            }
            else Rpm = Mathf.Lerp(0.14f, 1f, x);
            // Fren enerjisi: pedal bırakılınca depodaki enerji sabit güçle motora eklenir; lastik tutunması (TCS/ESC) onu da sınırlar.
            float vRel = Mathf.Max(12f, rb.linearVelocity.magnitude);
            bool release = drive && Energy > 1f && BrakePressure < 0.05f && GroundedWheels >= 2;
            float extra = release ? Mathf.Min(config.releasePower, Energy / dt) / vRel : 0f;
            if (release != Releasing) { Releasing = release; if (release) { ReleaseStrength = Charge; ReleaseStarted?.Invoke(Charge); } }
            force += extra;
            float cut = TractionControl(drive, dt, force);
            if (release) Energy = Mathf.Max(0f, Energy - extra * cut * Mathf.Max(1f, rb.linearVelocity.magnitude) * dt);
            force *= cut;
            DriveForce = drive ? force : 0f;
            _brakeWork = 0f;
            for (int i = 0; i < 4; i++)
            {
                float share = DriveShare(i);
                wheels[i].motorTorque = drive ? force * share * config.wheelRadius : 0f;
                float brake = 0f;
                if (!EngineOn) brake = config.holdBrakeTorque;
                else if (BrakePressure > 0f)
                {
                    float axle = IsFront(i) ? config.frontBrakeShare : 1f - config.frontBrakeShare;
                    brake = config.brakeForce * BrakePressure * axle * 0.5f * config.wheelRadius;
                    if (config.abs && wheels[i].GetGroundHit(out var h))
                    {
                        // Fren lastiğin yüküne göre ayarlıdır; tepeyi biraz aşar, fazlasını ABS alır. "kalan": yan yükten artan pay (sürtünme çemberi).
                        float yuk = Mathf.Min(1f, Mathf.Abs(h.sidewaysSlip) / config.sideExtremumSlip), kalan = Mathf.Sqrt(1f - yuk * yuk);
                        brake = Mathf.Min(brake, config.brakeBalance * config.fwdStiffness * Upgrades.Tire * _surface[i] * h.force * config.wheelRadius);
                        // ABS kayma arttıkça basıncı bırakır ama düz gidişe göre ayarlıdır: viraj yükü altındaki ön tekere yetişemez, teker kilitlenir ve
                        // araba dönmeyi bırakıp düz gider. Arka frenin payı baştan kısılır (fren dengesi); yoksa arka kilitlenip savrulur.
                        // Duran teker (havada frenle kilitlenip yere inen) en küçük frenle bile yeniden dönmez (WheelCollider): tam kilitte basınç sıfıra iner.
                        float kayma = BrakeSlip(h);
                        float coz = config.absRelease * Mathf.InverseLerp(config.absSlip, 1.8f * config.absSlip, kayma) + (1.35f - config.absRelease) * Mathf.InverseLerp(0.9f, 0.98f, kayma);
                        brake *= IsFront(i) ? Mathf.Max(0f, 1f - coz * kalan) : Mathf.Max(0f, 1f - coz) * kalan;
                    }
                }
                wheels[i].brakeTorque = brake;
                if (EngineOn) _brakeWork += brake * Mathf.Abs(wheels[i].rpm) * (2f * Mathf.PI / 60f) * dt;
            }

            // Yerçekimi çarpanı, hava direnci, aşağı bastırma, yuvarlanma direnci
            Vector3 v = rb.linearVelocity;
            float g = Physics.gravity.magnitude;
            rb.AddForce(Physics.gravity * (config.gravityMultiplier - 1f), ForceMode.Acceleration);
            rb.AddForce(-v * v.magnitude * Drag * (1f - MaxDraftReduction * Mathf.Clamp01(DraftFactor)), ForceMode.Force);
            float vf = Vector3.Dot(v, transform.forward);
            int grounded = 0;
            foreach (var w in wheels) if (w.isGrounded) grounded++;
            GroundedWheels = grounded;
            if (grounded == 0) AirStabilize(rb, v);
            rb.AddForce(-transform.up * Downforce * vf * vf, ForceMode.Force);
            if (grounded > 0)
            {
                if (v.sqrMagnitude > 0.01f)
                    rb.AddForce(-v.normalized * config.rollingResistance * config.mass * g * config.gravityMultiplier * grounded / 4f, ForceMode.Force);
            }

            // Viraj denge çubuğu
            AntiRoll(0, 1);
            AntiRoll(2, 3);
        }

        readonly float[] _surface = { 1f, 1f, 1f, 1f };

        /// <summary>
        /// Birleşik kayma: lastiğin tutunması tektir, frenle yan kuvvet arasında bölünür. WheelCollider iki yönü ayrı hesapladığından (aynı anda tam
        /// fren ve tam yan tutunma verir) iki kayma birleştirilip pay yönüne göre dağıtılır. Gaz tarafını stabilite kontrolü böler.
        /// </summary>
        void ShareGrip(in WheelHit h, out float forward, out float side)
        {
            forward = side = 1f;
            float f = BrakeSlip(h) / config.fwdExtremumSlip, y = Mathf.Abs(h.sidewaysSlip) / config.sideExtremumSlip, r = Mathf.Sqrt(f * f + y * y);
            if (f < 0.01f || r < 0.02f) return;
            float ka = config.fwdAsymptoteSlip / config.fwdExtremumSlip, ya = config.sideAsymptoteSlip / config.sideExtremumSlip;
            forward = f / r * Curve(r, ka, config.fwdAsymptoteValue) / Curve(f, ka, config.fwdAsymptoteValue);
            side = y < 0.01f ? Curve(r, ya, config.sideAsymptoteValue) / (2f * r) : y / r * Curve(r, ya, config.sideAsymptoteValue) / Curve(y, ya, config.sideAsymptoteValue);
        }

        /// <summary>Frendeki kayma (0 = dönüyor, 1 = kilitli). WheelHit.forwardSlip frende eksi, gazda artıdır (ölçüldü: Logs/viraj_iz).</summary>
        static float BrakeSlip(in WheelHit h) => Mathf.Max(0f, -h.forwardSlip);

        /// <summary>Lastik eğrisi (tepe = 1): kaymayla tepeye çıkar, ötesinde kayma sürtünmesine iner.</summary>
        static float Curve(float slip, float asymptoteAt, float asymptote)
            => slip < 1f ? slip * (2f - slip) : Mathf.Lerp(1f, asymptote, Mathf.SmoothStep(0f, 1f, (slip - 1f) / Mathf.Max(0.01f, asymptoteAt - 1f)));

        float _brakeWork;           // son adımda frenlerin dönen tekerlerden aldığı iş (J)
        float _keBefore, _heightBefore; bool _keKnown;
        /// <summary>
        /// Geri kazanım: son adımda kaybolan kinetik enerjiden hava ve yuvarlanma direncinin ve yokuşun payı düşülür; kalan, frenin
        /// aldığı enerjidir; dönen tekerin frene yaptığı işi aşamaz (kilitlenen teker dönmez, enerjisi lastikte ısıya gider). Sabit bir payı
        /// depoya girer. Eşik ya da zamanlama kuralı yoktur: ne kadar frenlenirse o kadar birikir.
        /// </summary>
        void Recover(Rigidbody rb, float dt)
        {
            float v = rb.linearVelocity.magnitude, ke = 0.5f * config.mass * v * v, y = rb.position.y;
            if (_keKnown && EngineOn && BrakePressure > 0f && GroundedWheels >= 2)
            {
                float g = Physics.gravity.magnitude * config.gravityMultiplier;
                float other = (Drag * v * v + config.rollingResistance * config.mass * g) * v * dt + config.mass * g * (y - _heightBefore);
                float braked = Mathf.Clamp(_keBefore - ke - other, 0f, _brakeWork);   // temasla kaybolan hız sayılmaz
                Energy = Mathf.Min(Capacity, Energy + Mathf.Min((float)LapModel.MaxRecover, config.recoverShare * Upgrades.EnergyFactor) * braked);
            }
            _keBefore = ke; _heightBefore = y; _keKnown = true;
        }

        /// <summary>
        /// Havada yunuslama dengesi: rampa dudağında arka süspansiyonun ittirmesiyle kazanılan öne dönme sönümlenir ve burun
        /// yatay ile uçuş yönü arasındaki bir açıya (airPitchFollow) yumuşakça hizalanır. Yalnızca tork uygular.
        /// </summary>
        void AirStabilize(Rigidbody rb, Vector3 v)
        {
            if (config.airPitchDamping <= 0f && config.airPitchAlign <= 0f) return;
            Vector3 right = transform.right;
            Vector3 flat = transform.forward; flat.y = 0f;
            if (flat.sqrMagnitude < 1e-4f) return;
            flat.Normalize();
            Vector3 target = flat;
            if (v.sqrMagnitude > 4f)
            {
                Vector3 vd = v.normalized;
                if (Vector3.Dot(vd, flat) > 0.2f) target = Vector3.Slerp(flat, vd, config.airPitchFollow);
            }
            float err = Vector3.SignedAngle(transform.forward, target, right) * Mathf.Deg2Rad;
            float pitchRate = Vector3.Dot(rb.angularVelocity, right);
            float acc = config.airPitchAlign * err - config.airPitchDamping * pitchRate;
            rb.AddTorque(right * acc, ForceMode.Acceleration);
        }

        /// <summary>
        /// Drift algılama (yalnızca ölçüm): yerdeyken ve yeterli hızda gövde ile hız yönü arasındaki gerçek kayma açısı
        /// driftEnterAngle'ı aşınca drift sayılır, driftExitAngle'ın altına inince ya da araç savrulunca (driftSpinAngle) biter.
        /// Drift tamamen fizikten doğar: lastiklerin tutunma sınırı, ağırlık aktarımı, arkaya ağırlıklı çekiş ve sürücünün
        /// kontra direksiyonu. Burada hiçbir kuvvet, tork ya da açı uygulanmaz.
        /// </summary>
        void UpdateDrift(Rigidbody rb, float dt)
        {
            Vector3 v = rb.linearVelocity;
            Vector3 flatV = new Vector3(v.x, 0f, v.z);
            Vector3 fwd = transform.forward; fwd.y = 0f;
            float speed = flatV.magnitude;
            DriftAngle = speed > 1f && fwd.sqrMagnitude > 1e-4f ? Vector3.SignedAngle(fwd, flatV, Vector3.up) : 0f;
            float a = Mathf.Abs(DriftAngle);
            bool ok = config.driftEnabled && EngineOn && GroundedWheels >= 2 && speed >= config.driftMinSpeed && a < config.driftSpinAngle;
            if (!Drifting && ok && a >= config.driftEnterAngle) SetDrift(true);
            else if (Drifting && (!ok || a < config.driftExitAngle)) SetDrift(false);
        }

        void SetDrift(bool on)
        {
            if (Drifting == on) return;
            Drifting = on;
            DriftChanged?.Invoke(on);
        }

        float _tcs = 1f;
        /// <summary>Çekiş kontrolünün son adımdaki tork payı (1 = kısıtsız).</summary>
        public float TcsFactor => _tcs;

        /// <summary>Stabilite kontrolünün ölçtüğü yanal ivme (m/s², hız × sapma hızı).</summary>
        public float LateralAccel { get; private set; }

        /// <summary>
        /// Çekiş ve stabilite kontrolü (gerçek arabalardaki TCS/ESC'nin motor kısmı; fren, direksiyon ve kaymaya dokunmaz):
        /// TCS: çekiş tekerlerinden birinin ileri kayması (patinaj) eşiği aşınca motor torku kısılır.
        /// ESC: yanal ivme (hız × sapma hızı) lastiklerin tutunma bütçesinin büyük kısmını kullanıyorsa, kalan bütçeye (sürtünme
        /// çemberi) sığmayan itiş kısılır; viraj içinde gaz aracı tutunma sınırının ötesine itmez. Giriş hızı fazlaysa araç yine kayar.
        /// </summary>
        float TractionControl(bool drive, float dt, float requested)
        {
            var rb = Body;
            Vector3 v = rb.linearVelocity;
            LateralAccel = Mathf.Abs(new Vector2(v.x, v.z).magnitude * rb.angularVelocity.y);
            if (!config.tractionControl && !config.stabilityControl) { _tcs = 1f; return 1f; }
            if (!drive) { _tcs = Mathf.MoveTowards(_tcs, 1f, config.tcsRecover * dt); return _tcs; }
            float spin = 0f;
            for (int i = 0; i < 4; i++)
            {
                if (DriveShare(i) <= 0.01f || !wheels[i].GetGroundHit(out var h)) continue;
                spin = Mathf.Max(spin, -h.forwardSlip);          // gazda kayma negatif
            }
            float want = 1f;
            if (config.tractionControl) want = Mathf.Min(want, 1f - (spin - config.tcsSlip) * 10f * config.tcsGain);
            if (config.stabilityControl && requested > 1f)
            {
                float budget = config.escGrip * Upgrades.Tire * config.escMargin;
                float aLong = LateralAccel >= budget ? 0f : Mathf.Sqrt(budget * budget - LateralAccel * LateralAccel);
                want = Mathf.Min(want, config.mass * aLong / requested);
            }
            want = Mathf.Clamp(want, 0.05f, 1f);
            _tcs = want < _tcs ? want : Mathf.MoveTowards(_tcs, want, config.tcsRecover * dt);
            return _tcs;
        }

        float DriveShare(int i)
        {
            switch (config.drive)
            {
                case DriveLayout.RearWheel: return IsFront(i) ? 0f : 0.5f;
                case DriveLayout.FrontWheel: return IsFront(i) ? 0.5f : 0f;
                default: return (IsFront(i) ? 1f - RearShare : RearShare) * 0.5f;
            }
        }

        /// <summary>Çekiş tekerlerinin ortalama çevre hızı (m/s); motor torku eğrisinin girdisi.</summary>
        float DrivenWheelSpeed()
        {
            float sum = 0f, wsum = 0f;
            for (int i = 0; i < 4; i++)
            {
                float s = DriveShare(i);
                if (s <= 0f) continue;
                sum += wheels[i].rpm * 2f * Mathf.PI / 60f * wheels[i].radius * s;
                wsum += s;
            }
            return wsum > 0f ? sum / wsum : 0f;
        }

        void AntiRoll(int left, int right)
        {
            var wl = wheels[left]; var wr = wheels[right];
            float travelL = 1f, travelR = 1f;
            bool gl = wl.GetGroundHit(out var hl), gr = wr.GetGroundHit(out var hr);
            if (gl) travelL = (-wl.transform.InverseTransformPoint(hl.point).y - wl.radius) / wl.suspensionDistance;
            if (gr) travelR = (-wr.transform.InverseTransformPoint(hr.point).y - wr.radius) / wr.suspensionDistance;
            float f = (travelL - travelR) * config.antiRoll;
            if (gl) Body.AddForceAtPosition(wl.transform.up * -f, wl.transform.position);
            if (gr) Body.AddForceAtPosition(wr.transform.up * f, wr.transform.position);
        }

        void LateUpdate()
        {
            // Görsel tekerlekler: fizik pozunu gövdeye göre yerelleştirip interpolasyonlu gövdeye bağla (titremesin).
            if (Body == null) return;
            var invRot = Quaternion.Inverse(Body.rotation);
            for (int i = 0; i < 4; i++)
            {
                if (wheelVisuals[i] == null || wheels[i] == null) continue;
                wheels[i].GetWorldPose(out Vector3 pos, out Quaternion rot);
                Vector3 local = invRot * (pos - Body.position);
                Quaternion lrot = invRot * rot;
                wheelVisuals[i].SetPositionAndRotation(transform.TransformPoint(local), transform.rotation * lrot);
            }
        }

        /// <summary>Görsel tekerlek tutucusu (0 FL, 1 FR, 2 RL, 3 RR); tekerleğin dönüşü ve direksiyonu bunu sürer.</summary>
        public Transform WheelVisual(int i) => wheelVisuals != null && i >= 0 && i < wheelVisuals.Length ? wheelVisuals[i] : null;

        internal void Bind(WheelCollider[] w, Transform[] visuals)
        {
            wheels = w;
            wheelVisuals = visuals;
        }
    }
}
