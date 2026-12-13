using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Track
{
    /// <summary>
    /// Pistin çevresine sunum amaçlı nesneler (binalar, ağaçlar, direkler) yerleştirir. Sonucu etkilemez: çarpıştırıcılar
    /// kaldırılır, nesneler yolun (banket dahil) en az <see cref="clearance"/> m dışında kalır. Aynı tohum → aynı yerleşim.
    /// TrackBuilder kurulumun sonunda Decorate() çağırır; nesneler TrackBuilder'ın çocuğu olduğundan yeniden kurulumda silinir.
    /// </summary>
    public sealed class TrackDecorator : MonoBehaviour
    {
        [Tooltip("Yola yakın sıra: büyük nesneler (bina vb.)")]
        public GameObject[] nearProps = new GameObject[0];
        [Tooltip("Aralara serpiştirilen küçük nesneler (ağaç, direk, tabela)")]
        public GameObject[] smallProps = new GameObject[0];
        [Tooltip("Uzak sıra (siluet)")]
        public GameObject[] farProps = new GameObject[0];
        public int seed = 1;
        [Tooltip("Yol kenarından (banket dahil) nesnenin en yakın noktasına en az mesafe (m)")]
        public float clearance = 6f;
        public float nearSpacing = 22f;
        public float smallSpacing = 9f;
        public float farSpacing = 30f;
        public float farOffset = 55f;
        [Tooltip("Nesne ölçeği (paketlerin birimi farklıysa)")]
        public float propScale = 1f;

        public int PlacedCount { get; private set; }

        readonly List<Vector3> _centre = new List<Vector3>();
        readonly List<float> _halfWidth = new List<float>();
        readonly List<(Vector3 pos, float r)> _placed = new List<(Vector3, float)>();
        System.Random _rnd;

        public void Decorate(TrackBuilder builder)
        {
            var path = builder.Path;
            if (path == null) return;
            var root = new GameObject("Decor").transform;
            root.SetParent(builder.transform, false);
            _rnd = new System.Random(seed);
            _placed.Clear();
            _centre.Clear(); _halfWidth.Clear();
            for (float d = 0f; d <= path.TotalLength; d += 3f)
            {
                _centre.Add(path.PointAt(d, 0f));
                _halfWidth.Add(TrackPieceGeometry.HalfWidth(5) + TrackPieceGeometry.ShoulderWidth);
            }
            PlacedCount = 0;
            float edge = TrackPieceGeometry.HalfWidth(5) + TrackPieceGeometry.ShoulderWidth;

            Row(path, root, nearProps, nearSpacing, edge + clearance, 10f, true, LayerNear, true);
            Row(path, root, smallProps, smallSpacing, edge + clearance * 0.5f, 6f, false, LayerSmall, false);
            Row(path, root, farProps, farSpacing, edge + farOffset, 40f, true, LayerFar, true);
            ApplyCullDistances(Camera.main);
        }

        /// <summary>Süs katmanları: küçük süsler yakında, yakın binalar orta mesafede çizilmeyi bırakır (uzak binalar sise kadar).</summary>
        public const int LayerSmall = 20, LayerNear = 21, LayerFar = 22;
        public const float SmallCull = 170f, NearCull = 420f;

        public static void ApplyCullDistances(Camera cam)
        {
            if (cam == null) return;
            var d = cam.layerCullDistances;
            d[LayerSmall] = SmallCull;
            d[LayerNear] = NearCull;
            cam.layerCullDistances = d;
            cam.layerCullSpherical = true;
        }

        void Row(TrackPath path, Transform root, GameObject[] props, float spacing, float minOffset, float jitter, bool faceRoad, int layer, bool shadows)
        {
            if (props == null || props.Length == 0) return;
            for (float d = spacing * 0.5f; d < path.TotalLength; d += spacing)
            {
                foreach (int side in new[] { -1, 1 })
                {
                    if (_rnd.NextDouble() < 0.2) continue;
                    var prefab = props[_rnd.Next(props.Length)];
                    if (prefab == null) continue;
                    float along = d + (float)(_rnd.NextDouble() - 0.5) * spacing * 0.4f;
                    along = Mathf.Clamp(along, 0f, path.TotalLength);

                    var go = Instantiate(prefab, root);
                    go.transform.localScale = prefab.transform.localScale * propScale;
                    StripPhysics(go, layer, shadows);
                    float radius = FootprintRadius(go);
                    float lateral = side * (minOffset + radius + (float)_rnd.NextDouble() * jitter);
                    var pos = path.PointAt(along, lateral);
                    pos.y = builderGroundY(path);
                    var toRoad = path.PointAt(along, 0f) - pos; toRoad.y = 0f;
                    var rot = faceRoad && toRoad.sqrMagnitude > 1e-4f
                        ? Quaternion.LookRotation(toRoad.normalized, Vector3.up)
                        : Quaternion.Euler(0f, (float)_rnd.NextDouble() * 360f, 0f);
                    go.transform.SetPositionAndRotation(pos, rot * prefab.transform.rotation);

                    if (!Clear(pos, radius, minOffset)) { DestroyImmediate(go); continue; }
                    _placed.Add((pos, radius));
                    PlacedCount++;
                }
            }
        }

        float builderGroundY(TrackPath path) => transform.position.y - TrackPieceGeometry.GroundDrop;

        bool Clear(Vector3 pos, float radius, float minOffset)
        {
            float need = minOffset + radius;
            float needSq = need * need;
            foreach (var c in _centre)
            {
                float dx = c.x - pos.x, dz = c.z - pos.z;
                if (dx * dx + dz * dz < needSq - 0.01f) return false;
            }
            foreach (var p in _placed)
            {
                float dx = p.pos.x - pos.x, dz = p.pos.z - pos.z;
                float r = p.r + radius + 0.5f;
                if (dx * dx + dz * dz < r * r) return false;
            }
            return true;
        }

        static float FootprintRadius(GameObject go)
        {
            var rs = go.GetComponentsInChildren<Renderer>(true);
            if (rs.Length == 0) return 1f;
            var b = rs[0].bounds;
            foreach (var r in rs) b.Encapsulate(r.bounds);
            var e = b.extents;
            return Mathf.Max(0.5f, Mathf.Sqrt(e.x * e.x + e.z * e.z));
        }

        static void StripPhysics(GameObject go, int layer, bool shadows)
        {
            foreach (var c in go.GetComponentsInChildren<Collider>(true)) DestroyImmediate(c);
            foreach (var rb in go.GetComponentsInChildren<Rigidbody>(true)) DestroyImmediate(rb);
            foreach (var mb in go.GetComponentsInChildren<MonoBehaviour>(true)) DestroyImmediate(mb);
            foreach (var t in go.GetComponentsInChildren<Transform>(true)) { t.gameObject.layer = layer; t.gameObject.isStatic = false; }
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
            {
                if (!shadows) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off;
                r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
            }
        }
    }
}
