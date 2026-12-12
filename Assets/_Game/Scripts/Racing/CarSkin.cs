using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Fizik aracın kutu gövdesini bir görsel model ile değiştirir (sunum katmanı; fizik ve çarpıştırıcılar aynı kalır).
    /// Model gövde boyuna ölçeklenir, tabanı gövde altına oturtulur. Modelin kendi lastikleri fizik tekerleklerinin görsel
    /// tutucularına taşınır (fizik tekerleğinin yarıçapına ölçeklenir; dönüş, direksiyon ve süspansiyonu izler) ve kutu
    /// tekerlekler gizlenir. Modelin çarpıştırıcıları ve betikleri kaldırılır.
    /// </summary>
    public static class CarSkin
    {
        public const string SkinName = "Skin";
        public const string TirePrefix = "SkinTire_";

        public static GameObject Apply(VehicleMotor motor, GameObject skinPrefab, float yawDeg = 0f)
        {
            if (motor == null || skinPrefab == null) return null;
            var cfg = motor.config;
            var root = motor.transform;
            var old = root.Find(SkinName);
            if (old != null) Object.DestroyImmediate(old.gameObject);
            for (int i = 0; i < 4; i++)
            {
                var h = motor.WheelVisual(i);
                if (h == null) continue;
                for (int k = h.childCount - 1; k >= 0; k--)
                    if (h.GetChild(k).name.StartsWith(TirePrefix)) Object.DestroyImmediate(h.GetChild(k).gameObject);
                foreach (var r in h.GetComponentsInChildren<Renderer>(true)) r.enabled = true;
            }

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
            var tires = new System.Collections.Generic.List<Transform>();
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

            // Yerel uzayda sınırlar → ölçek ve konum
            var b = LocalBounds(root, skin);
            if (b.size.z > 1e-3f)
            {
                float target = cfg != null ? cfg.bodySize.z * 1.08f : 4.2f;
                float s = target / b.size.z;
                skin.transform.localScale = Vector3.one * s;
                b = LocalBounds(root, skin);
            }
            float clearance = cfg != null ? cfg.bodyGroundClearance * 0.6f : 0.15f;
            skin.transform.localPosition += new Vector3(-b.center.x, clearance - b.min.y, -b.center.z);

            AttachTires(motor, root, tires, cfg != null ? cfg.wheelRadius : 0.35f);

            int layer = root.gameObject.layer;
            foreach (var t in skin.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = layer;
            return skin;
        }

        static bool IsTire(string name)
        {
            string l = name.ToLowerInvariant();
            return l.Contains("wheel") || l.Contains("tire") || l.Contains("tyre");
        }

        /// <summary>
        /// Her model lastiğini, gövdeye göre konumuna (sol/sağ, ön/arka) en yakın fizik tekerleğinin görsel tutucusuna taşır.
        /// Lastik merkezi tutucunun merkezine oturur, çapı fizik tekerleğinin çapına eşitlenir; tutucunun kendi görselleri gizlenir.
        /// </summary>
        static void AttachTires(VehicleMotor motor, Transform root, System.Collections.Generic.List<Transform> tires, float wheelRadius)
        {
            if (tires.Count == 0) return;
            var used = new bool[4];
            foreach (var tire in tires)
            {
                var rs = tire.GetComponentsInChildren<Renderer>(true);
                if (rs.Length == 0) continue;
                foreach (var r in rs) r.enabled = true;
                var wb = WorldBounds(rs);
                var lp = root.InverseTransformPoint(wb.center);
                int idx = (lp.z >= 0f ? 0 : 2) + (lp.x < 0f ? 0 : 1);
                var holder = motor.WheelVisual(idx);
                if (holder == null || used[idx]) { foreach (var r in rs) r.enabled = false; continue; }
                used[idx] = true;

                foreach (var r in holder.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
                // Tutucu dinlenmede gövdeyle aynı yöndedir; dünya pozunu koruyarak taşı, sonra ölçek ve merkez.
                var holderRot = holder.rotation;
                holder.rotation = root.rotation;
                tire.SetParent(holder, true);
                tire.name = TirePrefix + tire.name;
                float diameter = Mathf.Max(wb.size.y, 1e-3f);
                tire.localScale *= (wheelRadius * 2f) / diameter;
                var c = WorldBounds(rs).center;
                tire.position += holder.position - c;
                holder.rotation = holderRot;
            }
        }

        static Bounds WorldBounds(Renderer[] rs)
        {
            var b = rs[0].bounds;
            for (int i = 1; i < rs.Length; i++) b.Encapsulate(rs[i].bounds);
            return b;
        }

        static Bounds LocalBounds(Transform root, GameObject skin)
        {
            var rs = skin.GetComponentsInChildren<Renderer>(false);
            bool any = false;
            var b = new Bounds();
            foreach (var r in rs)
            {
                if (!r.enabled) continue;
                var wb = r.bounds;
                var c = wb.center; var e = wb.extents;
                for (int i = 0; i < 8; i++)
                {
                    var p = c + Vector3.Scale(e, new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1));
                    var lp = root.InverseTransformPoint(p);
                    if (!any) { b = new Bounds(lp, Vector3.zero); any = true; } else b.Encapsulate(lp);
                }
            }
            return b;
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
}
