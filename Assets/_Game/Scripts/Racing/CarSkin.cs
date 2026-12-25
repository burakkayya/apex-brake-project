using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Fizik aracın kutu gövdesini bir görsel model ile değiştirir (sunum katmanı; fizik ve çarpıştırıcılar aynı kalır).
    /// Model gövde boyuna ölçeklenir ve lastikleri yere değecek şekilde oturtulur. Modelin kendi lastikleri modeldeki
    /// yerlerinde (çamurluklarının içinde) kalır; fizik tekerleklerinden yalnızca dönüş, direksiyon açısı ve süspansiyon
    /// hareketi alınır (<see cref="SkinWheels"/>). Kutu tekerlekler gizlenir. İsteğe bağlı boya: modelin gövde rengi
    /// (palet dokusunda boya tohumu noktasındaki renk bölgesi) verilen renge boyanır (<see cref="CarPaint"/>).
    /// </summary>
    public static class CarSkin
    {
        public const string SkinName = "Skin";
        public const string TirePrefix = "SkinTire_";
        /// <summary>Model, lastikler ve stop lambalarının ebeveyni (fizik gövdesine sabit).</summary>
        public const string BodyName = "SkinBody";
        static readonly string[] Corners = { "FL", "FR", "RL", "RR" };

        public static GameObject Apply(VehicleMotor motor, GameObject skinPrefab, float yawDeg = 0f) =>
            Apply(motor, skinPrefab, yawDeg, null, Vector2.zero);

        /// <summary>Gerçek ölçülü model: bütün arabalar aynı <paramref name="scale"/> ile giyer, oranları modeldeki gibi kalır.</summary>
        public static GameObject ApplyScaled(VehicleMotor motor, GameObject skinPrefab, float scale) =>
            Apply(motor, skinPrefab, 0f, null, Vector2.zero, scale);

        /// <param name="scale">0: model fizik gövdesinin boyuna uydurulur (ölçüsü bilinmeyen modeller); &gt; 0: bu ölçekle giyer.</param>
        public static GameObject Apply(VehicleMotor motor, GameObject skinPrefab, float yawDeg, Color? paint, Vector2 paintSeedUv, float scale = 0f)
        {
            if (motor == null || skinPrefab == null) return null;
            var cfg = motor.config;
            var root = motor.transform;
            // Fren lambaları önceki modele taşınmış olabilir: yok olmasınlar diye köke geri al.
            var brakeLights = new List<Transform>();
            foreach (var n in new[] { "BrakeLightL", "BrakeLightR" })
            {
                var t = FindDeep(root, n);
                if (t != null) { t.SetParent(root, true); brakeLights.Add(t); }
            }
            var oldBody = root.Find(BodyName);
            if (oldBody != null) Object.DestroyImmediate(oldBody.gameObject);
            var old = root.Find(SkinName);
            if (old != null) Object.DestroyImmediate(old.gameObject);
            for (int k = root.childCount - 1; k >= 0; k--)
                if (root.GetChild(k).name.StartsWith(TirePrefix)) Object.DestroyImmediate(root.GetChild(k).gameObject);

            foreach (var n in new[] { "Body", "Cabin", "LightL", "LightR" })
            {
                var t = FindDeep(root, n);
                if (t != null && t.TryGetComponent<Renderer>(out var r)) r.enabled = false;
            }

            var skin = Object.Instantiate(skinPrefab);
            skin.name = SkinName;
            foreach (var c in skin.GetComponentsInChildren<Collider>(true)) Object.DestroyImmediate(c);
            foreach (var rb in skin.GetComponentsInChildren<Rigidbody>(true)) Object.DestroyImmediate(rb);
            foreach (var mb in skin.GetComponentsInChildren<MonoBehaviour>(true)) Object.DestroyImmediate(mb);
            var tires = new List<Transform>();
            foreach (var t in skin.GetComponentsInChildren<Transform>(true))
            {
                if (!IsTire(t.name) || (t.parent != null && IsTire(t.parent.name))) continue;
                tires.Add(t);
                foreach (var r in t.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
            }

            skin.transform.SetParent(root, false);
            skin.transform.localPosition = Vector3.zero;
            skin.transform.localRotation = Quaternion.Euler(0f, yawDeg, 0f);
            skin.transform.localScale = Vector3.one;

            // Yerel uzayda sınırlar (lastikler hariç) → ölçek ve yatay merkez
            var b = LocalBounds(root, skin);
            if (scale > 0f) { skin.transform.localScale = Vector3.one * scale; b = LocalBounds(root, skin); }
            else if (b.size.z > 1e-3f)
            {
                float target = cfg != null ? cfg.bodySize.z * 1.08f : 4.2f;
                skin.transform.localScale = Vector3.one * (target / b.size.z);
                b = LocalBounds(root, skin);
            }
            float clearance = cfg != null ? cfg.bodyGroundClearance * 0.6f : 0.15f;
            skin.transform.localPosition += new Vector3(-b.center.x, clearance - b.min.y, -b.center.z);

            if (paint.HasValue) CarPaint.Apply(skin, paintSeedUv, paint.Value);
            AttachTires(motor, root, skin, tires, cfg != null ? cfg.wheelRadius : 0.35f, scale > 0f);
            MountBrakeLights(root, skin, brakeLights);

            int layer = root.gameObject.layer;
            var bodyT = root.Find(BodyName);
            foreach (var t in (bodyT != null ? bodyT : skin.transform).GetComponentsInChildren<Transform>(true)) t.gameObject.layer = layer;
            return skin;
        }

        /// <summary>
        /// Stop lambalarını modelin arkasına (modelin genişliğine ve yüksekliğine göre) yerleştirir ve modele bağlar: araç nasıl
        /// hareket ederse etsin lambalar gövdeyle birlikte kalır. Işık rengini VehicleVisual sürer.
        /// </summary>
        static void MountBrakeLights(Transform root, GameObject skin, List<Transform> lights)
        {
            if (lights.Count == 0) return;
            var b = LocalBounds(root, skin);
            if (b.size.z < 0.1f) return;
            var parent = root.Find(BodyName) != null ? root.Find(BodyName) : skin.transform;
            foreach (var t in lights)
            {
                float side = t.name.EndsWith("L") ? -1f : 1f;
                t.SetParent(root, false);
                t.localRotation = Quaternion.identity;
                t.localScale = new Vector3(b.size.x * 0.2f, Mathf.Max(0.06f, b.size.y * 0.07f), 0.05f);
                t.localPosition = new Vector3(b.center.x + side * b.size.x * 0.32f, b.min.y + b.size.y * 0.55f, b.min.z - 0.01f);
                t.SetParent(parent, true);
            }
        }

        public static bool IsTire(string name)
        {
            string l = name.ToLowerInvariant();
            return l.Contains("wheel") || l.Contains("tire") || l.Contains("tyre");
        }

        /// <summary>
        /// Model lastiklerini köşelerine (gövdeye göre sol/sağ, ön/arka) göre eşleyip her biri için lastik merkezinde bir
        /// döndürme pivotu kurar. Gövde, lastiklerin altı dinlenmede yere (kök y = 0) değecek şekilde dikey kaydırılır.
        /// </summary>
        static void AttachTires(VehicleMotor motor, Transform root, GameObject skin, List<Transform> tires, float physRadius, bool flush)
        {
            var wheels = root.GetComponent<SkinWheels>();
            if (tires.Count == 0) { if (wheels != null) wheels.Clear(); return; }

            var found = new Transform[4];
            var rsOf = new Renderer[4][];
            var center = new Vector3[4];
            var radius = new float[4]; var halfWidth = new float[4];
            float bottomSum = 0f; int bottomN = 0;
            foreach (var tire in tires)
            {
                var rs = tire.GetComponentsInChildren<Renderer>(true);
                if (rs.Length == 0) continue;
                foreach (var r in rs) r.enabled = true;
                var lb = LocalBoundsOf(root, rs);
                int idx = (lb.center.z >= 0f ? 0 : 2) + (lb.center.x < 0f ? 0 : 1);
                if (found[idx] != null) { foreach (var r in rs) r.enabled = false; continue; }
                found[idx] = tire; rsOf[idx] = rs; center[idx] = lb.center; radius[idx] = lb.size.y * 0.5f; halfWidth[idx] = lb.size.x * 0.5f;
                bottomSum += lb.min.y; bottomN++;
            }
            if (bottomN == 0) { if (wheels != null) wheels.Clear(); return; }

            // Lastiklerin altı yere otursun.
            float lift = -bottomSum / bottomN;
            skin.transform.localPosition += Vector3.up * lift;

            if (wheels == null) wheels = root.gameObject.AddComponent<SkinWheels>();
            // Görsel drift ekseni: ön aksın ortası (arka dışarı savrulur).
            float frontZ = 0f; int fn = 0;
            for (int i = 0; i < 2; i++) if (found[i] != null) { frontZ += center[i].z; fn++; }
            frontZ = fn > 0 ? frontZ / fn : 0f;
            var body = new GameObject(BodyName).transform;
            body.SetParent(root, false);
            body.localPosition = new Vector3(0f, 0f, frontZ);
            body.localRotation = Quaternion.identity;
            skin.transform.SetParent(body, true);
            var pivots = new Transform[4];
            var shell = flush ? ShellPoints(root, skin, rsOf) : null;
            for (int i = 0; i < 4; i++)
            {
                if (found[i] == null) continue;
                var pivot = new GameObject(TirePrefix + Corners[i]).transform;
                pivot.SetParent(root, false);
                // Duruş: lastiğin dış yüzü kendi çamurluğunun hemen içinde durur. Ayna, kanat ya da etek ne kadar geniş olursa olsun lastik dışarı taşmaz.
                float outer = Mathf.Abs(center[i].x) + halfWidth[i], fender = flush ? FenderHalfWidth(shell, center[i] + Vector3.up * lift, radius[i]) : 0f;
                float push = fender > 0f ? Mathf.Clamp(fender - FenderInset - outer, -0.1f, 0.14f) * Mathf.Sign(center[i].x) : 0f;
                pivot.localPosition = center[i] + Vector3.up * lift;
                pivot.localRotation = Quaternion.identity;
                found[i].SetParent(pivot, true);
                pivot.localPosition += Vector3.right * push;
                pivot.SetParent(body, true);
                pivots[i] = pivot;
                var holder = motor.WheelVisual(i);
                if (holder != null) foreach (var r in holder.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
            }
            wheels.Bind(motor, pivots, radius, physRadius, body);
        }

        /// <summary>Lastiğin dış yüzü çamurluktan bu kadar (m) içeridedir.</summary>
        public const float FenderInset = 0.025f;

        /// <summary>Lastikler dışındaki parçaların köşe noktaları (kök uzayında).</summary>
        static List<Vector3> ShellPoints(Transform root, GameObject skin, Renderer[][] tires)
        {
            var pts = new List<Vector3>(); var v = new List<Vector3>();
            foreach (var mf in skin.GetComponentsInChildren<MeshFilter>(false))
            {
                var r = mf.GetComponent<Renderer>();
                if (r == null || !r.enabled || mf.sharedMesh == null || !mf.sharedMesh.isReadable) continue;
                bool tire = false; foreach (var rs in tires) if (rs != null && System.Array.IndexOf(rs, r) >= 0) tire = true;
                if (tire) continue;
                mf.sharedMesh.GetVertices(v); var m = root.worldToLocalMatrix * mf.transform.localToWorldMatrix;
                foreach (var p in v) pts.Add(m.MultiplyPoint3x4(p));
            }
            return pts;
        }

        /// <summary>Lastiğin üstündeki çamurluğun orta çizgiden uzaklığı: lastiğin önünde ve arkasında ayrı bakılır, dar olan alınır. Bulunamazsa 0.</summary>
        static float FenderHalfWidth(List<Vector3> shell, Vector3 wheel, float r)
        {
            float front = 0f, rear = 0f;
            foreach (var p in shell)
            {
                float dz = p.z - wheel.z, dy = p.y - wheel.y;
                if (p.x * wheel.x <= 0f || Mathf.Abs(dz) > r * 1.5f || dy < r * 0.2f || dy > r * 1.7f) continue;
                if (dz >= 0f) front = Mathf.Max(front, Mathf.Abs(p.x));
                if (dz <= 0f) rear = Mathf.Max(rear, Mathf.Abs(p.x));
            }
            return front > 0f && rear > 0f ? Mathf.Min(front, rear) : Mathf.Max(front, rear);
        }

        static Bounds LocalBoundsOf(Transform root, IList<Renderer> rs)
        {
            bool any = false;
            var b = new Bounds();
            foreach (var r in rs)
            {
                // Modelin kendi kutusu: dünya eksenli kutu, araç bir dünya eksenine bakmıyorken %30'a varan oranda büyük çıkar.
                var wb = r.localBounds; var rt = r.transform;
                var c = wb.center; var e = wb.extents;
                for (int i = 0; i < 8; i++)
                {
                    var p = c + Vector3.Scale(e, new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1));
                    var lp = root.InverseTransformPoint(rt.TransformPoint(p));
                    if (!any) { b = new Bounds(lp, Vector3.zero); any = true; } else b.Encapsulate(lp);
                }
            }
            return b;
        }

        static Bounds LocalBounds(Transform root, GameObject skin)
        {
            var list = new List<Renderer>();
            foreach (var r in skin.GetComponentsInChildren<Renderer>(false)) if (r.enabled) list.Add(r);
            return LocalBoundsOf(root, list);
        }

        static Transform FindDeep(Transform t, string name)
        {
            if (t.name == name) return t;
            for (int i = 0; i < t.childCount; i++)
            {
                var f = FindDeep(t.GetChild(i), name);
                if (f != null) return f;
            }
            return null;
        }
    }

    /// <summary>
    /// Model lastiklerini fizik tekerleklerine göre hareket ettirir: pivot modeldeki yerinde kalır, dikeyde fizik tekerinin
    /// süspansiyon hareketini izler, direksiyon açısıyla döner ve teker devriyle yuvarlanır. Konum fizik gövdesine göre verilir:
    /// görsel gövde yatıp dalarken (<see cref="BodySway"/>) lastikler yolda kalır. Dönüş hızı <see cref="maxSpinDegPerSec"/> ile
    /// sınırlıdır: beş kollu jant 60 karede bir karede 36 dereceden az dönerse ileri dönüyor görünür (vagon tekerleği etkisi).
    /// </summary>
    [DefaultExecutionOrder(10)]
    public sealed class SkinWheels : MonoBehaviour
    {
        public float maxSpinDegPerSec = 1900f;

        VehicleMotor _motor;
        Transform[] _pivots = new Transform[0];
        Vector3[] _rest = new Vector3[0];
        float[] _spin = new float[0];
        float[] _radius = new float[0];
        float _physRadius;

        Transform _body;

        public Transform Pivot(int i) => i >= 0 && i < _pivots.Length ? _pivots[i] : null;
        public Transform Body => _body;
        /// <summary>Görünen zemin fizik zemininden yüksekse lastikler bu kadar (m) kaldırılır.</summary>
        public float Lift { get; set; }

        /// <summary>Lastiğin görünen yol temas noktası; lastik modeli yoksa null.</summary>
        public Vector3? ContactPoint(int i)
        {
            var p = Pivot(i);
            if (p == null) return null;
            return p.position - transform.up * ModelRadius(i);
        }
        /// <summary>Lastik merkezinin dinlenmedeki yeri (araç köküne göre).</summary>
        public Vector3 RestPosition(int i) => i >= 0 && i < _rest.Length ? _rest[i] : Vector3.zero;
        public float ModelRadius(int i) => i >= 0 && i < _radius.Length ? _radius[i] : 0f;

        internal void Bind(VehicleMotor motor, Transform[] pivots, float[] radii, float physRadius, Transform body = null)
        {
            _motor = motor;
            _body = body;
            _pivots = pivots;
            _radius = radii;
            _physRadius = physRadius;
            _rest = new Vector3[pivots.Length];
            _spin = new float[pivots.Length];
            for (int i = 0; i < pivots.Length; i++) if (pivots[i] != null) _rest[i] = transform.InverseTransformPoint(pivots[i].position);
        }

        internal void Clear() { _pivots = new Transform[0]; _rest = new Vector3[0]; _spin = new float[0]; _radius = new float[0]; _body = null; }

        void LateUpdate()
        {
            if (_motor == null || _motor.Wheels == null) return;
            var root = transform;
            float dt = Time.deltaTime;
            for (int i = 0; i < _pivots.Length && i < 4; i++)
            {
                var p = _pivots[i];
                var w = _motor.Wheels[i];
                if (p == null || w == null) continue;
                float dy = 0f;
                var holder = _motor.WheelVisual(i);
                if (holder != null) dy = root.InverseTransformPoint(holder.position).y - _physRadius;
                float step = Mathf.Clamp(w.rpm * 6f * dt, -maxSpinDegPerSec * dt, maxSpinDegPerSec * dt);
                _spin[i] = Mathf.Repeat(_spin[i] + step, 360f);
                float yaw = VehicleMotor.IsFront(i) ? w.steerAngle : 0f;   // gerçek direksiyon açısı (kontra dahil)
                p.SetPositionAndRotation(root.TransformPoint(_rest[i] + Vector3.up * dy) + Vector3.up * Lift,
                    root.rotation * Quaternion.Euler(0f, yaw, 0f) * Quaternion.Euler(_spin[i], 0f, 0f));
            }
        }
    }
}
