using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using ApexBrake.Racing;
using ApexBrake.Track;

namespace ApexBrake.Editor
{
    /// <summary>
    /// Bölüm sahnesi (Race_Levels): pist LevelCatalog'dan (PieceLibrary ile) kurulur, çevre Asset Store paketlerinin
    /// prefab'larıyla (SimplePoly City) döşenir, araçlar Low Poly Cars modelleriyle giydirilir. Paketler projede yoksa
    /// sahne yine kurulur (kutu araçlar, dekorsuz pist).
    /// </summary>
    public static class LevelSceneBuilder
    {
        public const string ScenePath = "Assets/_Game/Scenes/Race_Levels.unity";
        const string LibraryPath = "Assets/_Game/Data/Pieces/PieceLibrary.asset";

        // Paket klasörlerini adlarıyla bulur (Asset Store paketleri farklı kök adlarıyla gelebilir).
        static readonly string[] CityFolderKeys = { "simplepoly", "simple poly" };
        static readonly string[] CarFolderKeys = { "low poly cars", "lowpolycars", "low_poly_cars", "mobile optimize", "awbme" };

        static readonly string[] BuildingKeys = { "building", "house", "shop", "tower", "office", "store", "apartment", "hotel", "bank", "hospital", "school", "station", "skyscraper", "cafe", "restaurant" };
        static readonly string[] SmallKeys = { "tree", "lamp", "light", "bush", "sign", "hydrant", "bench", "trash", "bin", "pole", "plant", "mailbox", "cone", "barrier", "fence", "hedge" };
        static readonly string[] CarKeys = { "car", "taxi", "police", "truck", "van", "jeep", "bus", "sedan", "suv", "pickup", "sport", "muscle", "vehicle" };
        static readonly string[] CarExclude = { "turret", "wheel", "tire", "tyre", "door", "parts", "demo", "scene", "camera", "canvas", "ui" };

        [MenuItem("Apex Brake/Bölümler/Sahneyi Üret")]
        public static void Build()
        {
            if (AssetDatabase.LoadAssetAtPath<PieceLibrary>(LibraryPath) == null) GrayboxPieceFactory.Generate();
            var library = AssetDatabase.LoadAssetAtPath<PieceLibrary>(LibraryPath);

            var cityPrefabs = PrefabsIn(CityFolderKeys);
            var carPrefabs = PrefabsIn(CarFolderKeys);
            var near = Filter(cityPrefabs, BuildingKeys, null);
            var small = Filter(cityPrefabs, SmallKeys, BuildingKeys);
            var cars = Filter(carPrefabs, CarKeys, CarExclude);
            if (cars.Count == 0) cars = carPrefabs.Where(p => !HasAny(p.name, CarExclude) && p.GetComponentsInChildren<Renderer>(true).Length > 0).ToList();
            Debug.Log($"[LevelSceneBuilder] şehir prefab {cityPrefabs.Count} (bina {near.Count}, küçük {small.Count}), araç prefab {carPrefabs.Count} (kullanılan {cars.Count})");

            GrayboxSceneBuilder.BuildScene(ScenePath, (builder, race, safe) =>
            {
                builder.library = library;
                builder.world = 1;
                builder.level = 1;
                builder.groundMaterial = GroundMaterial();

                var deco = builder.gameObject.AddComponent<TrackDecorator>();
                deco.nearProps = near.ToArray();
                deco.smallProps = small.ToArray();
                deco.farProps = near.ToArray();
                deco.seed = 7;

                if (cars.Count > 0) race.carSkins = cars.Take(5).ToArray();

                var label = GrayboxSceneBuilder.Text("Level", safe, new Vector2(0.5f, 1), new Vector2(0.5f, 1), new Vector2(0, -40),
                    new Vector2(700, 110), 70, TMPro.TextAlignmentOptions.Center);
                label.color = new Color(1f, 1f, 1f, 0.9f);

                var seq = race.gameObject.AddComponent<LevelSequence>();
                seq.race = race; seq.track = builder; seq.levelText = label;
                var cap = race.gameObject.AddComponent<GameplayCapture>();
                cap.race = race; cap.sequence = seq;
            });

            var scenes = new List<EditorBuildSettingsScene> { new EditorBuildSettingsScene(ScenePath, true) };
            scenes.Add(new EditorBuildSettingsScene("Assets/_Game/Scenes/Race_Graybox.unity", false));
            EditorBuildSettings.scenes = scenes.ToArray();
            AssetDatabase.SaveAssets();
            Debug.Log("[LevelSceneBuilder] " + ScenePath + " üretildi.");
        }

        static Material GroundMaterial()
        {
            const string path = "Assets/_Game/Materials/Ground_City.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null)
            {
                m = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                AssetDatabase.CreateAsset(m, path);
            }
            var c = new Color(0.42f, 0.55f, 0.36f);
            m.SetColor("_BaseColor", c); m.color = c;
            EditorUtility.SetDirty(m);
            return m;
        }

        internal static List<GameObject> PrefabsIn(string[] folderKeys)
        {
            var folders = AssetDatabase.GetSubFolders("Assets")
                .Where(f => HasAny(System.IO.Path.GetFileName(f), folderKeys)).ToArray();
            if (folders.Length == 0) return new List<GameObject>();
            return AssetDatabase.FindAssets("t:Prefab", folders)
                .Select(g => AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath(g)))
                .Where(p => p != null && p.GetComponentsInChildren<Renderer>(true).Length > 0)
                .OrderBy(p => p.name).ToList();
        }

        static List<GameObject> Filter(List<GameObject> all, string[] include, string[] exclude) =>
            all.Where(p => HasAny(p.name, include) && (exclude == null || !HasAny(p.name, exclude))).ToList();

        static bool HasAny(string s, string[] keys)
        {
            string l = s.ToLowerInvariant();
            return keys.Any(k => l.Contains(k));
        }

        /// <summary>Batchmode girişi: parçaları ve bölüm sahnesini üretir.</summary>
        public static void BuildAllBatch()
        {
            GrayboxPieceFactory.Generate();
            Build();
            if (Application.isBatchMode) EditorApplication.Exit(0);
        }
    }
}
