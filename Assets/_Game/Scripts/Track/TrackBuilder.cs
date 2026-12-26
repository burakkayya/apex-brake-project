using System;
using System.Collections.Generic;
using UnityEngine;
using ApexBrake.Game;
using UnityEngine.Splines;
using ApexBrake.Simulation;

namespace ApexBrake.Track
{
    public sealed class TrackBuilder : MonoBehaviour
    {
        public LevelRecipe recipe;
        [Tooltip("Doluysa ve level > 0 ise pist LevelCatalog'daki bölümden kurulur (recipe yerine)")]
        public PieceLibrary library;
        public int world = 1;
        [Tooltip("0 = recipe kullanılır; 1..10 = LevelCatalog bölümü")]
        public int level;
        [Tooltip("Yol dışı zemin görünümü (boşsa çalışma anında düz renk)")]
        public Material groundMaterial;
        /// <summary>
        /// İsteğe bağlı yüzey teması (alt mesh sırası: yol, banket, etek). Boş bırakılan malzeme parçanın kendi malzemesini korur.
        /// Rampa ve tümsekte yol yüzeyi değişmez (renkli kalır ki oyuncu engeli uzaktan görsün); banket ve etek yine temalanır.
        /// </summary>
        public Material roadSurface, shoulderSurface, skirtSurface;
        [Tooltip("Zeminin pistin dış sınırlarından taşma payı (m)")]
        public float groundMargin = 150f;

        /// <summary>Pist her kurulduğunda (Build/BuildFromIds başarıyla bittiğinde) çağrılır; dekor vb. sunum katmanları için.</summary>
        public event Action<TrackBuilder> Built;

        public TrackLayout Layout { get; private set; }
        public TrackPath Path { get; private set; }
        public GameObject Ground { get; private set; }

        /// <summary>Parça kimliklerinden (ApexBrake.Game.PieceIds) çalışma anı tarifi kurar ve Build() çağırır.</summary>
        public void BuildFromIds(IReadOnlyList<string> ids, PieceLibrary library)
        {
            if (ids == null || library == null) throw new ArgumentException("Recipe rule: ids and library must be set.");
            var r = ScriptableObject.CreateInstance<LevelRecipe>();
            r.name = "Runtime_Level";
            r.pieces = new List<TrackPieceAsset>(ids.Count);
            for (int i = 0; i < ids.Count; i++)
            {
                var a = library.Find(ids[i]);
                if (a == null) throw new ArgumentException($"Recipe rule: piece id '{ids[i]}' ({i}) is not in the library.");
                r.pieces.Add(a);
            }
            recipe = r;
            BuildCore();
        }

        /// <summary>Çocukları temizler, parçaları uç uca dizer, Layout ve Path üretir, altına Ground zeminini kurar.
        /// Geçersiz tarifte ArgumentException fırlatır (yalnızca üretilen çocukları temizleyip yeniden fırlatır).</summary>
        void ApplySurface(GameObject go, TrackPieceAsset asset)
        {
            if (roadSurface == null && shoulderSurface == null && skirtSurface == null) return;
            bool obstacleSurface = !string.IsNullOrEmpty(asset.id) && PieceIds.IsKnown(asset.id)
                && (PieceIds.Shape(asset.id).Kind == ShapeKind.Ramp || PieceIds.Shape(asset.id).Kind == ShapeKind.Bump);
            foreach (var mr in go.GetComponentsInChildren<MeshRenderer>(true))
            {
                var mats = mr.sharedMaterials;
                if (mats.Length < 3) continue;
                if (roadSurface != null && !obstacleSurface) mats[0] = roadSurface;
                if (shoulderSurface != null) mats[1] = shoulderSurface;
                if (skirtSurface != null) mats[2] = skirtSurface;
                mr.sharedMaterials = mats;
            }
        }

        public void Build()
        {
            if (library != null && level > 0)
            {
                BuildFromIds(ApexBrake.Game.LevelCatalog.Get(world, level).Pieces, library);
                return;
            }
            BuildCore();
        }

        void BuildCore()
        {
            Clear();
            Layout = null;
            Path = null;
            Ground = null;
            if (recipe == null || recipe.pieces == null)
                throw new ArgumentException("Recipe rule: recipe and its piece list must be set.");

            var defs = new List<TrackPieceDef>();
            var path = new TrackPath();
            Vector3 pos = transform.position;
            Quaternion rot = transform.rotation;

            try
            {
                for (int i = 0; i < recipe.pieces.Count; i++)
                {
                    var asset = recipe.pieces[i];
                    if (asset == null || asset.prefab == null)
                        throw new ArgumentException($"Recipe rule: piece {i} and its prefab must be set.");

                    var go = Instantiate(asset.prefab, pos, rot, transform);
                    go.SetActive(true);
                    go.name = $"{i:00}_{asset.name}";
                    ApplySurface(go, asset);
                    var container = go.GetComponent<SplineContainer>();
                    if (container == null)
                        throw new ArgumentException($"Recipe rule: prefab of piece {i} needs a SplineContainer.");

                    foreach (var col in go.GetComponentsInChildren<Collider>(true))
                    {
                        col.gameObject.layer = TrackLayers.Road;
                        col.sharedMaterial = col.name == TrackPieceGeometry.ShoulderName ? TrackLayers.ShoulderMaterial : TrackLayers.RoadMaterial;
                    }

                    float length = container.Splines[0].GetLength();
                    defs.Add(asset.ToDef(length));
                    path.Add(container, length, asset.laneCount);

                    // Çıkış noktası ve yatay yön: sıradaki parça buraya hizalanır.
                    TrackPath.EvaluateWorld(container, 1f, out Vector3 endPos, out Vector3 endTan, out Vector3 endUp);
                    pos = endPos;
                    var flat = new Vector3(endTan.x, 0f, endTan.z);
                    if (flat.sqrMagnitude > 1e-8f) rot = Quaternion.LookRotation(flat, Vector3.up);
                }

                Layout = new TrackLayout(defs);
                path.Finish();
                Path = path;
                BuildRunOut();
                BuildGround();
                var deco = GetComponent<TrackDecorator>();
                if (deco != null && deco.enabled) deco.Decorate(this);
                Physics.SyncTransforms();
                Built?.Invoke(this);
            }
            catch
            {
                Clear();
                throw;
            }
        }

        /// <summary>Bitişten sonraki düz yolun uzunluğu (m): araba çizgiyi son hızda geçse de asfaltta durur.</summary>
        public const float RunOutLength = 200f;

        /// <summary>
        /// Bitişten sonra görünen yol düz devam eder; fizik yolu da aynı yükseklikte devam etmezse araba 0,5 m alttaki zemine düşüp
        /// asfaltın içinde kalır. Görünmeyen, yol malzemeli bir kutu yeterlidir.
        /// </summary>
        void BuildRunOut()
        {
            float total = Path.TotalLength, half = Mathf.Max(TrackPieceGeometry.HalfWidth(5), Path.HalfWidthAt(total)) + TrackPieceGeometry.ShoulderWidth;
            var f = Path.ForwardAt(total); f.y = 0f; f.Normalize();
            const float thickness = 1f, overlap = 0.5f;
            var go = new GameObject("RunOut") { layer = TrackLayers.Road };
            go.transform.SetParent(transform, false);
            go.transform.SetPositionAndRotation(Path.PointAt(total, 0f) + f * ((RunOutLength - overlap) * 0.5f) - Vector3.up * (thickness * 0.5f), Quaternion.LookRotation(f, Vector3.up));
            var box = go.AddComponent<BoxCollider>();
            box.size = new Vector3(half * 2f, thickness, RunOutLength + overlap);
            box.sharedMaterial = TrackLayers.RoadMaterial;
        }

        void BuildGround()
        {
            var min = new Vector3(float.MaxValue, 0f, float.MaxValue);
            var max = new Vector3(float.MinValue, 0f, float.MinValue);
            for (float d = 0f; d <= Path.TotalLength; d += 2f)
            {
                var p = Path.PointAt(d, 0f);
                min = Vector3.Min(min, p); max = Vector3.Max(max, p);
            }
            var end = Path.PointAt(Path.TotalLength, 0f) + Path.ForwardAt(Path.TotalLength) * RunOutLength;
            min = Vector3.Min(min, end); max = Vector3.Max(max, end);
            min -= new Vector3(groundMargin, 0f, groundMargin);
            max += new Vector3(groundMargin, 0f, groundMargin);

            var g = GameObject.CreatePrimitive(PrimitiveType.Cube);
            g.name = "Ground";
            g.layer = TrackLayers.Ground;
            g.transform.SetParent(transform, false);
            const float thickness = 2f;
            float top = transform.position.y - TrackPieceGeometry.GroundDrop;
            g.transform.SetPositionAndRotation(new Vector3((min.x + max.x) * 0.5f, top - thickness * 0.5f, (min.z + max.z) * 0.5f), Quaternion.identity);
            g.transform.localScale = new Vector3(max.x - min.x, thickness, max.z - min.z);
            var col = g.GetComponent<Collider>();
            col.sharedMaterial = TrackLayers.GroundMaterial;
            var mr = g.GetComponent<MeshRenderer>();
            if (groundMaterial != null) mr.sharedMaterial = groundMaterial;
            else
            {
                if (_defaultGround == null)
                {
                    var c = new Color(0.36f, 0.45f, 0.30f);
                    _defaultGround = new Material(mr.sharedMaterial) { name = "Ground_Runtime", color = c };
                    if (_defaultGround.HasProperty("_BaseColor")) _defaultGround.SetColor("_BaseColor", c);
                }
                mr.sharedMaterial = _defaultGround;
            }
            Ground = g;
        }

        static Material _defaultGround;

        void Clear()
        {
            for (int i = transform.childCount - 1; i >= 0; i--)
                DestroyImmediate(transform.GetChild(i).gameObject);
        }
    }
}
