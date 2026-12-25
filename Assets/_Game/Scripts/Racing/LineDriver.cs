using UnityEngine;
using ApexBrake.Track;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Sanal sürücünün direksiyonu: ileriye bakan saf takip (pure pursuit). Hıza bağlı mesafe (≈ 0,35 sn × hız,
    /// en az 6 m) ilerideki hedef çizgi noktasına yönelir. Lastikler tutunamazsa araç yine kayar; kayma sırasındaki
    /// karşı direksiyon bu takibin doğal sonucudur. Hızı, konumu ya da dönüşü yazmaz.
    /// </summary>
    [DefaultExecutionOrder(-20)]
    [RequireComponent(typeof(VehicleMotor))]
    public sealed class LineDriver : MonoBehaviour
    {
        public float lookAheadTime = 0.35f;
        public float minLookAhead = 6f;

        public TrackPath Path { get; set; }
        /// <summary>İzlenecek çizgi (pist merkezinden, + sağ).</summary>
        public float TargetLateral { get; set; }
        /// <summary>Son izdüşüm.</summary>
        public float Distance { get; private set; }
        public float Lateral { get; private set; }
        public TrackPose Pose { get; private set; }

        /// <summary>
        /// Oyuncunun parmağıyla seçtiği çizgi için iz takibi: hedef çizginin yanal hızı ve ivmesi de bilinir, direksiyon gecikmeden ve
        /// taşmadan izler. Kapalıyken (botlar) saf takip kullanılır. Yalnızca direksiyon açısı verir; sonucu lastik belirler.
        /// </summary>
        public bool Follow { get; set; }
        public float TargetLateralSpeed { get; set; }
        public float TargetLateralAccel { get; set; }
        [Header("İz takibi (oyuncu)")]
        public float followStiffness = 20f, followDamping = 8f, previewTime = 0.06f;
        [Tooltip("Ön lastiğin en çok kayma açısı (derece): sürücü lastiği tepe tutunmanın ötesine kırmaz")]
        public float maxFrontSlip = 11f;
        [Tooltip("Düzeltmenin isteyebileceği en çok yanal ivme (m/s²)")]
        public float followMaxAccel = 9f;

        VehicleMotor _motor;
        bool _hasPose;

        void Awake()
        {
            _motor = GetComponent<VehicleMotor>();
            _motor.Placed += ResetProjection;
        }

        /// <summary>İzdüşüm ipucunu sıfırlar (yeniden doğma / yeni pist).</summary>
        public void ResetProjection() { _hasPose = false; Refresh(); }

        void Refresh()
        {
            if (Path == null || _motor == null || _motor.Body == null) return;
            Pose = Path.Project(_motor.Body.position, _hasPose ? Distance : -1f);
            _hasPose = true;
            Distance = Pose.Distance;
            Lateral = Pose.Lateral;
        }

        void FixedUpdate()
        {
            if (Path == null) return;
            Refresh();
            var rb = _motor.Body;
            var cfg = _motor.config;
            float wheelBase = cfg != null ? cfg.wheelBase : 2.6f;
            float maxSteer = cfg != null ? cfg.maxSteerAngle : 30f;

            Vector3 v = rb.linearVelocity; v.y = 0f;
            if (Follow && v.magnitude > 6f) { _motor.SteerInput = Mathf.Clamp(FollowSteer(rb, v, wheelBase) / maxSteer, -1f, 1f); return; }
            float look = Mathf.Max(minLookAhead, lookAheadTime * v.magnitude);
            Vector3 target = Path.PointAt(Distance + look, TargetLateral);
            Vector3 rear = rb.position - rb.rotation * Vector3.forward * (wheelBase * 0.5f);
            Vector3 local = Quaternion.Inverse(rb.rotation) * (target - rear);
            local.y = 0f;
            float ld = Mathf.Max(local.magnitude, 0.5f);
            float alpha = Mathf.Atan2(local.x, local.z);
            float steer = Mathf.Atan(2f * wheelBase * Mathf.Sin(alpha) / ld) * Mathf.Rad2Deg;

            _motor.SteerInput = Mathf.Clamp(steer / maxSteer, -1f, 1f);
        }

        /// <summary>
        /// Hedef çizgiyi izleten ön teker açısı (derece, + sağ). Arabanın vurma merkezi (ağırlık merkezinin Iz/(m·b) önündeki nokta)
        /// izletilir: o noktanın yanal ivmesi yalnız ön aksın kuvvetine bağlıdır, arka aksın gecikmesi karışmaz. İstenen ivme ön lastiğin
        /// yan kuvvetine, o da lastik eğrisinin tersiyle kayma açısına çevrilir; tutunma yetmezse araba gerçekten dışarı açılır.
        /// </summary>
        float FollowSteer(Rigidbody rb, Vector3 v, float wheelBase)
        {
            float speed = v.magnitude, half = wheelBase * 0.5f, yaw = rb.angularVelocity.y;
            Vector3 along = Path.ForwardAt(Distance); along.y = 0f; along.Normalize();
            var side = new Vector3(along.z, 0f, -along.x);
            Vector3 nose = rb.rotation * Vector3.forward; nose.y = 0f; nose.Normalize();
            float ahead = rb.inertiaTensor.y / Mathf.Max(1f, rb.mass * half);
            float c = Path.CurvatureAt(Mathf.Min(Distance + ahead + speed * previewTime, Path.TotalLength - 0.1f));
            c /= Mathf.Max(0.3f, 1f - c * Lateral);                                   // çizginin kendi yarıçapı
            float sin = Vector3.Dot(nose, side), cos = Vector3.Dot(nose, along);
            float y = Lateral + ahead * sin, yv = Vector3.Dot(v, side) + ahead * (yaw - c * speed) * cos;
            float want = Mathf.Clamp(TargetLateralAccel + followStiffness * (TargetLateral - y) + followDamping * (TargetLateralSpeed - yv), -followMaxAccel, followMaxAccel);
            var cfg = _motor.config;
            float peak = cfg != null ? cfg.sideExtremumSlip : 0.2f, grip = (cfg != null ? cfg.frontSideStiffness * cfg.sideExtremumValue : 1.2f) * Physics.gravity.magnitude;
            float need = (want + speed * speed * c) / grip;
            float slip = Mathf.Sign(need) * peak * (1f - Mathf.Sqrt(1f - Mathf.Min(0.99f, Mathf.Abs(need))));
            slip = Mathf.Clamp(slip, -maxFrontSlip * Mathf.Deg2Rad, maxFrontSlip * Mathf.Deg2Rad);
            Vector3 lv = Quaternion.Inverse(rb.rotation) * v;                          // ön aksın hız yönü
            return (Mathf.Atan2(lv.x + yaw * half, Mathf.Max(1f, lv.z)) + slip) * Mathf.Rad2Deg;
        }
    }
}
