using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Gövdenin görünen ağırlığı (yalnızca sunum): fizik gövdesinin ölçülen ivmesi bir yayı sürer; görsel gövde frende dalar, gazda
    /// çöker, virajda dışa yatar ve bir kez geri sallanır. Gerçek süspansiyon hareketi ≈ 1 derecedir ve arkadan görünmez; burada aynı
    /// ivme büyütülerek gösterilir. Lastikler yolda kalır (<see cref="SkinWheels"/>), fizik değişmez.
    /// </summary>
    [DefaultExecutionOrder(8)]
    [RequireComponent(typeof(VehicleMotor))]
    public sealed class BodySway : MonoBehaviour
    {
        [Tooltip("1 g ivmede açı (derece)")]
        public float pitchPerG = 3.1f, rollPerG = 4.2f;
        public float maxPitch = 4.5f, maxRoll = 5f;
        [Tooltip("Yayın frekansı (Hz) ve sönümü (1 = sallanmaz)")]
        public float frequency = 2.3f, damping = 0.42f;
        public float maxHeave = 0.05f;

        VehicleMotor _motor; SkinWheels _wheels;
        Transform _body; Vector3 _rest;
        Vector3 _x, _v, _prevVel; bool _has;      // x: dalış, y: çökme (m), z: yatma
        Vector3 _a;

        /// <summary>Görünen dalış (+ burun aşağı) ve yatma (+ sola), derece.</summary>
        public float Pitch => _x.x;
        public float Roll => _x.z;
        /// <summary>Görünen zemin fizik zemininden yüksekse gövde bu kadar (m) kaldırılır.</summary>
        public float Lift { get; set; }

        void Awake() { _motor = GetComponent<VehicleMotor>(); _motor.Placed += ResetState; }

        /// <summary>Yeni giydirilen gövdeyi bağlar.</summary>
        public void Bind(SkinWheels wheels)
        {
            _wheels = wheels; _body = wheels != null ? wheels.Body : null;
            if (_body != null) _rest = _body.localPosition;
            ResetState();
        }

        public void ResetState() { _x = _v = _a = Vector3.zero; _has = false; }

        void FixedUpdate()
        {
            if (_motor == null || _motor.Body == null) return;
            float dt = Time.fixedDeltaTime; var rb = _motor.Body;
            Vector3 vel = rb.linearVelocity;
            if (!_has) { _prevVel = vel; _has = true; }
            Vector3 acc = Quaternion.Inverse(rb.rotation) * ((vel - _prevVel) / dt); _prevVel = vel;
            _a = Vector3.Lerp(_a, Vector3.ClampMagnitude(acc, 40f), 1f - Mathf.Exp(-dt / 0.045f));   // tek adımlık temas sıçramaları süzülür
            float g = 9.81f;
            var want = new Vector3(
                Mathf.Clamp(-_a.z / g * pitchPerG, -maxPitch, maxPitch),
                Mathf.Clamp(-_a.y * 0.004f, -maxHeave, maxHeave),
                Mathf.Clamp(_a.x / g * rollPerG, -maxRoll, maxRoll));
            float w = 2f * Mathf.PI * frequency;
            _v += ((want - _x) * (w * w) - _v * (2f * damping * w)) * dt;
            _x += _v * dt;
        }

        void LateUpdate()
        {
            if (_body == null) return;
            Vector3 x = _x + _v * Mathf.Clamp(Time.time - Time.fixedTime, 0f, Time.fixedDeltaTime);
            float idle = _motor.Body != null && _motor.Body.linearVelocity.sqrMagnitude < 4f ? 0.12f * Mathf.Sin(Time.time * 61f) * (0.4f + _motor.Rpm) : 0f;   // rölanti titremesi
            var rot = Quaternion.Euler(x.x, 0f, x.z + idle);
            var c = new Vector3(0f, 0.28f, 0f);
            _body.localPosition = c + rot * (_rest - c) + Vector3.up * x.y;
            _body.localRotation = rot;
            if (Lift > 0f) _body.position += Vector3.up * Lift;
        }
    }
}
