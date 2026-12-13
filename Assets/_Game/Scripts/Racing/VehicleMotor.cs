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

        /// <summary>Rüzgar arkası (0..1; yarış yöneticisi yazar): öndeki aracın arkasında hava direnci en çok %30 azalır ve azami hız %4'e kadar artar.</summary>
        public float DraftFactor { get; set; }
        public const float MaxDraftReduction = 0.3f;
        /// <summary>Tam rüzgar arkasında azami hıza eklenen pay (hava direnci azalınca daha yükseğe çıkabilme).</summary>
        public const float DraftTopSpeed = 0.04f;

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
        /// <summary>Drift görünümü sürüyor mu (hızlı viraj; bkz. UpdateDrift).</summary>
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
            Body.centerOfMass = new Vector3(0f, config.centerOfMassHeight, config.centerOfMassForward);
            foreach (var w in wheels)
            {
                if (w == null) continue;
                w.mass = config.wheelMass;
                w.radius = config.wheelRadius;
                w.suspensionDistance = config.suspensionDistance;
                w.forceAppPointDistance = 0f;
                w.suspensionSpring = new JointSpring { spring = config.spring, damper = config.damper, targetPosition = config.targetPosition };
                w.wheelDampingRate = 0.25f;
            }
            if (wheels[0] != null) wheels[0].ConfigureVehicleSubsteps(5f, 12, 15);
            ApplyFriction();
        }

        void ApplyFriction()
        {
            if (config == null) return;
            for (int i = 0; i < 4; i++) SetFriction(i, 1f);
        }

        void SetFriction(int i, float surface, float sideScale = 1f)
        {
            var w = wheels[i];
            if (w == null) return;
            float tire = Upgrades.Tire * surface;
            w.forwardFriction = new WheelFrictionCurve
            {
                extremumSlip = config.fwdExtremumSlip, extremumValue = config.fwdExtremumValue,
                asymptoteSlip = config.fwdAsymptoteSlip, asymptoteValue = config.fwdAsymptoteValue,
                stiffness = config.fwdStiffness * tire,
            };
            w.sidewaysFriction = new WheelFrictionCurve
            {
                extremumSlip = config.sideExtremumSlip, extremumValue = config.sideExtremumValue,
                asymptoteSlip = config.sideAsymptoteSlip, asymptoteValue = config.sideAsymptoteValue,
                stiffness = (IsFront(i) ? config.frontSideStiffness : config.rearSideStiffness) * tire * sideScale,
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
            SetDrift(false); VisualDriftAngle = 0f;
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

            // Yüzey sürtünmesi: her tekerin değdiği malzemenin sürtünme oranı (WheelCollider malzemeyi kendisi okumaz).
            for (int i = 0; i < 4; i++)
            {
                float surface = 1f;
                if (wheels[i].GetGroundHit(out var hit)) surface = TrackLayers.FrictionRatio(hit.collider);
                SetFriction(i, surface);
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
            DriveForce = drive ? force : 0f;
            for (int i = 0; i < 4; i++)
            {
                float share = DriveShare(i);
                wheels[i].motorTorque = drive ? force * share * config.wheelRadius : 0f;
                float brake = 0f;
                if (!EngineOn) brake = config.holdBrakeTorque;
                else if (Brake)
                {
                    float axle = IsFront(i) ? config.frontBrakeShare : 1f - config.frontBrakeShare;
                    brake = config.brakeForce * axle * 0.5f * config.wheelRadius;
                    if (config.abs && wheels[i].GetGroundHit(out var h) && h.forwardSlip > config.absSlip) brake *= 0.5f;
                }
                wheels[i].brakeTorque = brake;
            }

            // Yerçekimi çarpanı, hava direnci, aşağı bastırma, yuvarlanma direnci
            Vector3 v = rb.linearVelocity;
            float g = Physics.gravity.magnitude;
            rb.AddForce(Physics.gravity * (config.gravityMultiplier - 1f), ForceMode.Acceleration);
            rb.AddForce(-v * v.magnitude * config.dragCoefficient * (1f - MaxDraftReduction * Mathf.Clamp01(DraftFactor)), ForceMode.Force);
            float vf = Vector3.Dot(v, transform.forward);
            int grounded = 0;
            foreach (var w in wheels) if (w.isGrounded) grounded++;
            GroundedWheels = grounded;
            if (grounded == 0) AirStabilize(rb, v);
            rb.AddForce(-transform.up * config.downforceCoefficient * vf * vf, ForceMode.Force);
            if (grounded > 0)
            {
                if (v.sqrMagnitude > 0.01f)
                    rb.AddForce(-v.normalized * config.rollingResistance * config.mass * g * config.gravityMultiplier * grounded / 4f, ForceMode.Force);
            }

            // Viraj denge çubuğu
            AntiRoll(0, 1);
            AntiRoll(2, 3);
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

        LineDriver _line;

        /// <summary>Virajın istediği yanal ivmenin lastik kapasitesine oranı (bulunduğu yerde).</summary>
        public float CornerDemand { get; private set; }
        /// <summary>Görsel drift açısı (derece; + = gövde hız yönünün sağında / sağa dönüşte). Fiziği etkilemez.</summary>
        public float VisualDriftAngle { get; private set; }

        /// <summary>
        /// Drift (görsel): yerdeyken ve yeterli hızda, virajın istediği yanal ivme (v²·eğrilik; bulunduğu yer ya da önümüzdeki
        /// 0,5 sn) lastik kapasitesinin driftDemandStart oranını aşınca drift görünümü başlar: gövde virajın içine döner
        /// (talep arttıkça driftAngleMin → driftAngleMax). Fizik hiç değişmez (tutunma, frenleme, savrulma aynen); bu yüzden
        /// oyunu ne kolaylaştırır ne zorlaştırır. Çok hızlı girilen virajda araç fizikle zaten kayar/savrulur.
        /// </summary>
        void UpdateDrift(Rigidbody rb, float dt)
        {
            if (_line == null) _line = GetComponent<LineDriver>();
            Vector3 v = rb.linearVelocity;
            Vector3 flatV = new Vector3(v.x, 0f, v.z);
            Vector3 fwd = transform.forward; fwd.y = 0f;
            float speed = flatV.magnitude;
            DriftAngle = speed > 1f && fwd.sqrMagnitude > 1e-4f ? Vector3.SignedAngle(fwd, flatV, Vector3.up) : 0f;

            float kappa = 0f, kappaNow = 0f;
            if (_line != null && _line.Path != null)
            {
                kappaNow = _line.Path.CurvatureAt(_line.Distance);
                kappa = kappaNow;
                for (int k = 1; k <= 2; k++)
                {
                    float c = _line.Path.CurvatureAt(_line.Distance + speed * 0.25f * k);
                    if (Mathf.Abs(c) > Mathf.Abs(kappa)) kappa = c;
                }
            }
            float grip = Mathf.Max(1f, config.driftGripRef * Upgrades.Tire);
            CornerDemand = speed * speed * Mathf.Abs(kappaNow) / grip;
            float demand = Mathf.Max(CornerDemand, speed * speed * Mathf.Abs(kappa) / grip * 0.9f);

            bool grounded = GroundedWheels >= 2;
            bool can = config.driftEnabled && EngineOn && _line != null && grounded && speed >= config.driftMinSpeed;
            if (!Drifting && can && demand >= config.driftDemandStart) SetDrift(true);
            else if (Drifting && (!can || demand < config.driftDemandEnd)) SetDrift(false);

            float want = 0f;
            if (Drifting)
            {
                float k01 = Mathf.InverseLerp(config.driftDemandStart, 1f, demand);
                want = Mathf.Sign(kappa) * Mathf.Lerp(config.driftAngleMin, config.driftAngleMax, k01);
            }
            // Fiziksel kayma zaten gövdeyi döndürüyorsa görsel ek o kadar azalır (toplam görünür açı = en büyüğü).
            float physical = -DriftAngle;   // + = gövde hızın sağında
            if (want != 0f && Mathf.Sign(physical) == Mathf.Sign(want)) want = Mathf.Sign(want) * Mathf.Max(0f, Mathf.Abs(want) - Mathf.Abs(physical));
            float rate = Mathf.Abs(want) > Mathf.Abs(VisualDriftAngle) ? config.driftAngleRateIn : config.driftAngleRateOut;
            VisualDriftAngle = Mathf.MoveTowards(VisualDriftAngle, want, rate * dt);
        }

        void SetDrift(bool on)
        {
            if (Drifting == on) return;
            Drifting = on;
            DriftChanged?.Invoke(on);
        }

        float DriveShare(int i)
        {
            switch (config.drive)
            {
                case DriveLayout.RearWheel: return IsFront(i) ? 0f : 0.5f;
                case DriveLayout.FrontWheel: return IsFront(i) ? 0.5f : 0f;
                default: return (IsFront(i) ? 1f - config.rearDriveShare : config.rearDriveShare) * 0.5f;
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
