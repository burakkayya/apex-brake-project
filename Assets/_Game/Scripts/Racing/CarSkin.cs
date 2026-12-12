using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Fizik aracın kutu gövdesini bir görsel model ile değiştirir (sunum katmanı; fizik ve çarpıştırıcılar aynı kalır).
    /// Model gövde boyuna ölçeklenir, tabanı gövde altına oturtulur; modelin kendi tekerlekleri gizlenir (fizik tekerlekleri
    /// döner ve süspansiyonla oynar). Modelin çarpıştırıcıları ve betikleri kaldırılır.
    /// </summary>
    public static class CarSkin
    {
        public const string SkinName = "Skin";

        public static GameObject Apply(VehicleMotor motor, GameObject skinPrefab, float yawDeg = 0f)
        {
            if (motor == null || skinPrefab == null) return null;
            var cfg = motor.config;
            var root = motor.transform;
            var old = root.Find(SkinName);
            if (old != null) Object.DestroyImmediate(old.gameObject);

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
            foreach (var t in skin.GetComponentsInChildren<Transform>(true))
            {
                string ln = t.name.ToLowerInvariant();
                if (ln.Contains("wheel") || ln.Contains("tire") || ln.Contains("tyre"))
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

            int layer = root.gameObject.layer;
            foreach (var t in skin.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = layer;
            return skin;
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
