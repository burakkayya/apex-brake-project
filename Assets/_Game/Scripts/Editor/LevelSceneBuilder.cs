using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using ApexBrake.Racing;
using ApexBrake.Track;

namespace ApexBrake.Editor
{
    /// <summary>
    /// Bölüm sahnesi (Race): pist LevelCatalog'dan (PieceLibrary ile) kurulur, çevre Asset Store paketlerinin
    /// prefab'larıyla (SimplePoly City) döşenir, araçlar Low Poly Cars modelleriyle giydirilir. Paketler projede yoksa
    /// sahne yine kurulur (kutu araçlar, dekorsuz pist).
    /// </summary>
    public static class LevelSceneBuilder
    {
        public const string ScenePath = "Assets/_Game/Scenes/Race.unity";
        const string OldScenePath = "Assets/_Game/Scenes/Race_Levels.unity";
        const string LibraryPath = "Assets/_Game/Data/Pieces/PieceLibrary.asset";

        // Paket klasörlerini adlarıyla bulur (Asset Store paketleri farklı kök adlarıyla gelebilir).
        static readonly string[] CityFolderKeys = { "simplepoly", "simple poly" };
        static readonly string[] CarFolderKeys = { "low poly cars", "lowpolycars", "low_poly_cars", "mobile optimize", "awbme" };

        static readonly string[] BuildingKeys = { "building", "house", "shop", "tower", "office", "store", "apartment", "hotel", "bank", "hospital", "school", "station", "skyscraper", "cafe", "restaurant" };
        static readonly string[] SmallKeys = { "tree", "lamp", "light", "bush", "sign", "hydrant", "bench", "trash", "bin", "pole", "plant", "mailbox", "cone", "barrier", "fence", "hedge" };
        static readonly string[] CarKeys = { "car", "taxi", "police", "truck", "van", "jeep", "bus", "sedan", "suv", "pickup", "sport", "muscle", "vehicle" };
        static readonly string[] CarExclude = { "turret", "wheel", "tire", "tyre", "door", "parts", "demo", "scene", "camera", "canvas", "ui", "military", "monster", "plane", "air" };
        static readonly string[] FxFolderKeys = { "prometeo" };
        /// <summary>Araç sınıfı kimliği → paket prefab adında aranan anahtar.</summary>
        static readonly (string id, string key)[] ClassModelKeys =
        {
            ("van", "n van"), ("pickup", "pick up"), ("hatchback", "hatchback"), ("classic", "classic"),
            ("police", "police"), ("muscle", "muscle"), ("sport", "sport car"),
        };
        const string CarModelsPath = "Assets/_Game/Data/CarModels.asset";
        const string FxPath = "Assets/_Game/Data/VehicleFx.asset";
        const string FxMatDir = "Assets/_Game/Materials/Fx";
        static readonly string[] CarPreferred = { "sport", "muscle", "hatchback", "classic", "police", "van", "pick" };
        static readonly string[] NearExclude = { "stadium", "sky", "factory", "floor", "tile" };
        static readonly string[] SmallExclude = { "roof", "tile", "floor", "chair", "billboard", "windmill", "house" };

        [MenuItem("Apex Brake/Bölümler/Sahneyi Üret")]
        public static void Build()
        {
            if (AssetDatabase.LoadAssetAtPath<PieceLibrary>(LibraryPath) == null) GrayboxPieceFactory.Generate();
            var library = AssetDatabase.LoadAssetAtPath<PieceLibrary>(LibraryPath);

            int converted = ConvertLegacyMaterials(CityFolderKeys) + ConvertLegacyMaterials(CarFolderKeys);
            if (converted > 0) Debug.Log($"[LevelSceneBuilder] {converted} eski (built-in) malzeme URP/Lit'e çevrildi.");
            var cityRoad = CityRoadMaterials();
            var carModels = BuildCarModels();
            var fxSet = BuildFxSet();
            var cityPrefabs = PrefabsIn(CityFolderKeys);
            var carPrefabs = PrefabsIn(CarFolderKeys);
            var near = Filter(cityPrefabs, BuildingKeys, NearExclude);
            var far = cityPrefabs.Where(p => HasAny(p.name, new[] { "sky" })).ToList();
            if (far.Count == 0) far = near;
            var small = Filter(cityPrefabs, SmallKeys, SmallExclude);
            var cars = Filter(carPrefabs, CarKeys, CarExclude)
                .OrderBy(p => Rank(p.name)).ThenBy(p => p.name).ToList();
            if (cars.Count == 0) cars = carPrefabs.Where(p => !HasAny(p.name, CarExclude) && p.GetComponentsInChildren<Renderer>(true).Length > 0).ToList();
            Debug.Log($"[LevelSceneBuilder] şehir prefab {cityPrefabs.Count} (bina {near.Count}, uzak {far.Count}, küçük {small.Count}), araç prefab {carPrefabs.Count} (kullanılan {cars.Count})");

            GrayboxSceneBuilder.BuildScene(ScenePath, (builder, race, safe) =>
            {
                builder.library = library;
                builder.world = 1;
                builder.level = 1;
                builder.groundMaterial = GroundMaterial();
                if (cityRoad != null)
                {
                    builder.roadSurface = cityRoad.Value.road;
                    builder.shoulderSurface = cityRoad.Value.shoulder;
                    builder.skirtSurface = cityRoad.Value.skirt;
                }

                var deco = builder.gameObject.AddComponent<TrackDecorator>();
                deco.nearProps = near.ToArray();
                deco.smallProps = small.ToArray();
                deco.farProps = far.ToArray();
                deco.seed = 7;
                // Yola yakın ve sık nesneler hız hissini artırır (yanından geçen her direk/bina bir hız işaretidir).
                deco.clearance = 3.5f;
                deco.nearSpacing = 17f;
                deco.smallSpacing = 6.5f;

                if (cars.Count > 0) race.carSkins = cars.Take(5).ToArray();
                race.carModels = carModels;
                race.fx = fxSet;

                // Sahnede varsayılan yazı tipi; tema yazı tipi (dinamik TMP varlığı) çalışma anında uygulanır (RaceSession) —
                // dinamik yazı tipine sahneden başvurmak oyuncu derlemesinde sahne dosyasını bozuyordu.
                var label = GrayboxSceneBuilder.Text("Level", safe, new Vector2(0.5f, 1), new Vector2(0.5f, 1), new Vector2(0, -35),
                    new Vector2(420, 90), 60, TMPro.TextAlignmentOptions.Center);
                label.color = new Color(1f, 1f, 1f, 0.95f);

                ApplyCityLook();
                race.gameObject.AddComponent<RaceAudio>().race = race;
                var session = race.gameObject.AddComponent<RaceSession>();
                session.race = race; session.track = builder; session.levelText = label;

                // Oyunda ödül paneli (geliştirme sahnesinin sonuç paneli kaldırılır).
                var oldPanel = safe.GetComponentInChildren<RaceResultPanel>(true);
                if (oldPanel != null) Object.DestroyImmediate(oldPanel.gameObject);
                var reward = safe.gameObject.AddComponent<ApexBrake.UI.RewardPanel>();
                reward.session = session;
                reward.parent = safe;
                var tut = safe.gameObject.AddComponent<ApexBrake.UI.TutorialDirector>();
                tut.session = session; tut.input = race.input; tut.parent = safe;
                var pause = new GameObject("Pause").AddComponent<ApexBrake.UI.PausePanel>();
                pause.session = session;
            });
            if (AssetDatabase.LoadAssetAtPath<SceneAsset>(OldScenePath) != null) AssetDatabase.DeleteAsset(OldScenePath);

            FlowSceneBuilder.BuildBoot();
            FlowSceneBuilder.BuildMain(carModels);
            EditorBuildSettings.scenes = new[]
            {
                new EditorBuildSettingsScene(FlowSceneBuilder.BootPath, true),
                new EditorBuildSettingsScene(FlowSceneBuilder.MainPath, true),
                new EditorBuildSettingsScene(ScenePath, true),
                new EditorBuildSettingsScene("Assets/_Game/Scenes/Race_Graybox.unity", false),
            };
            AssetDatabase.SaveAssets();
            Debug.Log("[LevelSceneBuilder] " + ScenePath + " üretildi.");
        }

        const string CityMatDir = "Assets/_Game/Materials/City";
        const string CityVolumePath = "Assets/_Game/Data/CityVolumeProfile.asset";

        /// <summary>
        /// Şehir görünümü: prosedürel gökyüzü, ufukta doğrusal sis (uzak binalar pusa karışır), sıcak güneş, hafif bloom, canlı renk,
        /// hafif vinyet ve düşük hareket bulanıklığı; FXAA. Açık sahnenin RenderSettings'ine ve ışık/kamera/volume nesnelerine uygulanır.
        /// </summary>
        static void ApplyCityLook()
        {
            var light = Object.FindAnyObjectByType<Light>();
            if (light != null)
            {
                light.color = new Color(1f, 0.95f, 0.86f);
                light.intensity = 1.35f;
                light.shadowStrength = 0.8f;
                light.transform.rotation = Quaternion.Euler(42f, -35f, 0f);
            }
            var sky = AssetDatabase.LoadAssetAtPath<Material>(CityMatDir + "/Sky_City.mat");
            if (sky == null) { sky = new Material(Shader.Find("Skybox/Procedural")); EnsureFolder(CityMatDir); AssetDatabase.CreateAsset(sky, CityMatDir + "/Sky_City.mat"); }
            sky.SetFloat("_SunSize", 0.035f);
            sky.SetFloat("_AtmosphereThickness", 0.85f);
            sky.SetColor("_SkyTint", new Color(0.42f, 0.58f, 0.85f));
            sky.SetColor("_GroundColor", new Color(0.42f, 0.46f, 0.44f));
            sky.SetFloat("_Exposure", 1.25f);
            EditorUtility.SetDirty(sky);
            RenderSettings.skybox = sky;
            RenderSettings.sun = light;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Skybox;
            RenderSettings.ambientIntensity = 1.1f;
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = new Color(0.70f, 0.79f, 0.90f);
            RenderSettings.fogStartDistance = 180f;
            RenderSettings.fogEndDistance = 760f;

            var cam = Object.FindAnyObjectByType<Camera>();
            if (cam != null)
            {
                cam.clearFlags = CameraClearFlags.Skybox;
                var data = cam.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
                if (data != null)
                {
                    data.renderPostProcessing = true;
                    data.antialiasing = UnityEngine.Rendering.Universal.AntialiasingMode.FastApproximateAntialiasing;
                }
            }
            var vol = Object.FindAnyObjectByType<UnityEngine.Rendering.Volume>();
            if (vol != null) vol.sharedProfile = CityVolumeProfile();
        }

        /// <summary>Renk/son işleme profili (yarış ve garaj ortak).</summary>
        internal static UnityEngine.Rendering.VolumeProfile CityVolumeProfile()
        {
            EnsureFolder("Assets/_Game/Data");
            var p = AssetDatabase.LoadAssetAtPath<UnityEngine.Rendering.VolumeProfile>(CityVolumePath);
            if (p == null) { p = ScriptableObject.CreateInstance<UnityEngine.Rendering.VolumeProfile>(); AssetDatabase.CreateAsset(p, CityVolumePath); }
            T Get<T>() where T : UnityEngine.Rendering.VolumeComponent
            {
                if (!p.TryGet<T>(out var c)) { c = p.Add<T>(true); AssetDatabase.AddObjectToAsset(c, p); }
                c.active = true;
                return c;
            }
            var bloom = Get<UnityEngine.Rendering.Universal.Bloom>();
            bloom.intensity.Override(0.6f); bloom.threshold.Override(1.05f); bloom.scatter.Override(0.65f);
            var tone = Get<UnityEngine.Rendering.Universal.Tonemapping>();
            tone.mode.Override(UnityEngine.Rendering.Universal.TonemappingMode.Neutral);
            var color = Get<UnityEngine.Rendering.Universal.ColorAdjustments>();
            color.postExposure.Override(0.15f); color.contrast.Override(14f); color.saturation.Override(18f);
            var vig = Get<UnityEngine.Rendering.Universal.Vignette>();
            vig.intensity.Override(0.2f); vig.smoothness.Override(0.45f);
            var blur = Get<UnityEngine.Rendering.Universal.MotionBlur>();
            blur.mode.Override(UnityEngine.Rendering.Universal.MotionBlurMode.CameraOnly);
            blur.quality.Override(UnityEngine.Rendering.Universal.MotionBlurQuality.Low);
            blur.intensity.Override(0.12f);
            EditorUtility.SetDirty(p);
            AssetDatabase.SaveAssets();
            return p;
        }

        /// <summary>
        /// Şehir paketinin yol görünümünü pistin kendi (eğrisel) meshine uygular: asfalt ve şerit çizgisi renkleri paketin
        /// Road.png paletinden alınıp şerit dokusu üretilir, banket paketin beton döşeme dokusunu kullanır. Paketin hazır yol
        /// parçaları ızgara karolarıdır (90° köşe, kavşak); pistin 45°/180° ve farklı yarıçaplı virajlarına oturmadığı için
        /// mesh olarak değil doku olarak kullanılır. Paket yoksa null (pist gri kutu renklerinde kalır).
        /// </summary>
        static (Material road, Material shoulder, Material skirt)? CityRoadMaterials()
        {
            var folders = FoldersFor(CityFolderKeys);
            if (folders.Length == 0) return null;
            string palettePath = null, concretePath = null;
            foreach (var g in AssetDatabase.FindAssets("t:Texture2D", folders))
            {
                var path = AssetDatabase.GUIDToAssetPath(g);
                var file = System.IO.Path.GetFileNameWithoutExtension(path).ToLowerInvariant();
                if (file == "road") palettePath = path;
                else if (file == "road concrete tile") concretePath = path;
            }
            if (palettePath == null) return null;

            // Paleti içe aktarma ayarlarından bağımsız oku (okunabilir olmasa da).
            var palette = new Texture2D(2, 2);
            palette.LoadImage(System.IO.File.ReadAllBytes(palettePath));
            Color Sample(float u, float vFromTop) => palette.GetPixelBilinear(u, 1f - vFromTop);
            Color asphalt = Sample(0.62f, 0.80f);
            Color marking = Sample(0.56f, 0.10f);
            Color curb = Sample(0.25f, 0.50f);
            Object.DestroyImmediate(palette);

            EnsureFolder(CityMatDir);
            const string lanePath = CityMatDir + "/RoadLanes.png";
            const int W = 64, H = 128;
            var tex = new Texture2D(W, H, TextureFormat.RGBA32, true);
            var px = new Color[W * H];
            for (int y = 0; y < H; y++)
                for (int x = 0; x < W; x++)
                {
                    // u tam sayılarında şerit sınırı: dokunun iki kenarında yarım çizgi; v'nin ilk yarısı çizgi, ikinci yarısı boşluk.
                    bool line = (x < 2 || x >= W - 2) && y < H / 2;
                    float n = Mathf.PerlinNoise(x * 0.35f, y * 0.35f) * 0.04f - 0.02f;
                    var c = line ? marking : asphalt;
                    px[y * W + x] = new Color(c.r + n, c.g + n, c.b + n, 1f);
                }
            tex.SetPixels(px); tex.Apply();
            System.IO.File.WriteAllBytes(lanePath, tex.EncodeToPNG());
            Object.DestroyImmediate(tex);
            AssetDatabase.ImportAsset(lanePath, ImportAssetOptions.ForceUpdate);
            if (AssetImporter.GetAtPath(lanePath) is TextureImporter ti)
            {
                ti.wrapMode = TextureWrapMode.Repeat; ti.anisoLevel = 4; ti.mipmapEnabled = true;
                ti.SaveAndReimport();
            }

            var road = LitMat(CityMatDir + "/Road_City_Asphalt.mat", Color.white, AssetDatabase.LoadAssetAtPath<Texture2D>(lanePath));
            var shoulder = LitMat(CityMatDir + "/Road_City_Sidewalk.mat", Color.white,
                concretePath != null ? AssetDatabase.LoadAssetAtPath<Texture2D>(concretePath) : null);
            var skirt = LitMat(CityMatDir + "/Road_City_Curb.mat", curb * 0.8f, null);
            return (road, shoulder, skirt);
        }

        /// <summary>
        /// Araç sınıfı → model kütüphanesi. Her sınıf için paket prefab'ı adından bulunur; boya tohumu, modelin gövdesinde
        /// (lastikler hariç) en geniş alanı kaplayan palet bölgesinin UV ortalamasıdır. Boyama çalışma anında dokuyu okuduğu
        /// için paketin palet dokusu okunabilir yapılır.
        /// </summary>
        static CarModelLibrary BuildCarModels()
        {
            EnsureFolder("Assets/_Game/Data");
            var lib = AssetDatabase.LoadAssetAtPath<CarModelLibrary>(CarModelsPath);
            if (lib == null) { lib = ScriptableObject.CreateInstance<CarModelLibrary>(); AssetDatabase.CreateAsset(lib, CarModelsPath); }
            lib.entries.Clear();
            var prefabs = PrefabsIn(CarFolderKeys);
            var models = new List<(string id, GameObject prefab, float[] area, Vector2[] sum, Texture2D tex)>();
            foreach (var (id, key) in ClassModelKeys)
            {
                var prefab = prefabs.FirstOrDefault(p => p.name.ToLowerInvariant().Contains(key) && !HasAny(p.name, CarExclude));
                if (prefab == null) continue;
                PaintAreas(prefab, out var area, out var sum, out var tex);
                if (tex != null) MakeReadable(tex);
                models.Add((id, prefab, area, sum, tex));
            }
            // Modellerin çoğunun kullandığı palet bölgeleri ortaktır (cam, lastik, krom, far): boya adayı değildir.
            int bins = PaintBins * PaintBins;
            var shared = new bool[bins];
            if (models.Count >= 3)
                for (int b = 0; b < bins; b++)
                {
                    int users = models.Count(m => m.area[b] > 0.03f * m.area.Sum());
                    shared[b] = users >= Mathf.CeilToInt(models.Count * 0.6f);
                }
            foreach (var m in models)
            {
                var seed = PickPaint(m.area, m.sum, shared, m.tex);
                lib.entries.Add(new CarModelLibrary.Entry { classId = m.id, prefab = m.prefab, paintSeedUv = seed, yaw = 0f });
                Debug.Log($"[LevelSceneBuilder] sınıf {m.id}: {m.prefab.name}, boya tohumu {seed}");
            }
            EditorUtility.SetDirty(lib);
            return lib;
        }

        const int PaintBins = 64;

        /// <summary>Modelin gövdesindeki (lastikler ve ışıyan malzemeler hariç) üçgen alanının palet UV ızgarasına dağılımı.</summary>
        static void PaintAreas(GameObject prefab, out float[] area, out Vector2[] sum, out Texture2D tex)
        {
            tex = null;
            area = new float[PaintBins * PaintBins];
            sum = new Vector2[PaintBins * PaintBins];
            foreach (var mf in prefab.GetComponentsInChildren<MeshFilter>(true))
            {
                if (HasAny(mf.name, new[] { "tire", "wheel", "tyre" }) || mf.sharedMesh == null) continue;
                var mr = mf.GetComponent<MeshRenderer>();
                var mesh = mf.sharedMesh;
                Vector3[] v; Vector2[] uv;
                try { v = mesh.vertices; uv = mesh.uv; } catch { continue; }
                if (uv == null || uv.Length != v.Length) continue;
                for (int sub = 0; sub < mesh.subMeshCount; sub++)
                {
                    var mat = mr != null && sub < mr.sharedMaterials.Length ? mr.sharedMaterials[sub] : null;
                    if (mat == null || !mat.HasProperty("_BaseMap") || !(mat.GetTexture("_BaseMap") is Texture2D t)) continue;
                    if (mat.IsKeywordEnabled("_EMISSION")) continue;
                    tex = t;
                    var tris = mesh.GetTriangles(sub);
                    for (int i = 0; i + 2 < tris.Length; i += 3)
                    {
                        int a = tris[i], b = tris[i + 1], c = tris[i + 2];
                        float ar = Vector3.Cross(v[b] - v[a], v[c] - v[a]).magnitude * 0.5f;
                        var cuv = (uv[a] + uv[b] + uv[c]) / 3f;
                        float u = Mathf.Repeat(cuv.x, 1f), w = Mathf.Repeat(cuv.y, 1f);
                        int bin = Mathf.Clamp((int)(w * PaintBins), 0, PaintBins - 1) * PaintBins + Mathf.Clamp((int)(u * PaintBins), 0, PaintBins - 1);
                        area[bin] += ar; sum[bin] += new Vector2(u, w) * ar;
                    }
                }
            }
        }

        /// <summary>Boya tohumu: ortak olmayan, çok koyu olmayan en geniş bölgenin UV ortalaması.</summary>
        static Vector2 PickPaint(float[] area, Vector2[] sum, bool[] shared, Texture2D tex)
        {
            Texture2D pixels = null;
            var path = tex != null ? AssetDatabase.GetAssetPath(tex) : null;
            if (!string.IsNullOrEmpty(path) && System.IO.File.Exists(path))
            {
                pixels = new Texture2D(2, 2);
                pixels.LoadImage(System.IO.File.ReadAllBytes(path));
            }
            var order = Enumerable.Range(0, area.Length).Where(i => area[i] > 0f).OrderByDescending(i => area[i]).ToList();
            if (order.Count == 0) return new Vector2(0.5f, 0.5f);
            Vector2 pick = sum[order[0]] / area[order[0]];
            // 1) Geniş (en büyük bölgenin en az %10'u) ve doygun renkli bölge: tek renkli gövdeler.
            if (pixels != null)
            {
                float maxArea = area[order[0]];
                foreach (int i in order)
                {
                    if (area[i] < 0.1f * maxArea) break;
                    var uv = sum[i] / area[i];
                    Color.RGBToHSV(pixels.GetPixelBilinear(uv.x, uv.y), out _, out float sat, out float val);
                    if (sat >= 0.4f && val >= 0.25f) { Object.DestroyImmediate(pixels); return uv; }
                }
            }
            // 2) Yoksa (beyaz/iki tonlu gövdeler): ortak olmayan, çok koyu olmayan en geniş bölge.
            foreach (int i in order)
            {
                if (shared[i]) continue;
                var uv = sum[i] / area[i];
                if (pixels != null)
                {
                    Color.RGBToHSV(pixels.GetPixelBilinear(uv.x, uv.y), out _, out _, out float val);
                    if (val < 0.2f) continue;
                }
                pick = uv;
                break;
            }
            if (pixels != null) Object.DestroyImmediate(pixels);
            return pick;
        }

        static void MakeReadable(Texture2D tex)
        {
            var path = AssetDatabase.GetAssetPath(tex);
            if (AssetImporter.GetAtPath(path) is TextureImporter ti && !ti.isReadable)
            {
                ti.isReadable = true;
                ti.SaveAndReimport();
            }
        }

        /// <summary>
        /// Efekt seti (PROMETEO paketi): lastik dumanı prefab'ı, motor ve lastik sesi. Paketin malzemeleri built-in shader
        /// kullandığı için duman ve iz malzemeleri URP parçacık shader'ıyla ayrıca üretilir. Paket yoksa null.
        /// </summary>
        static VehicleFxSet BuildFxSet()
        {
            var folders = FoldersFor(FxFolderKeys);
            if (folders.Length == 0) return null;
            GameObject smoke = null; AudioClip engine = null, screech = null;
            foreach (var g in AssetDatabase.FindAssets("t:Prefab", folders))
            {
                var path = AssetDatabase.GUIDToAssetPath(g);
                if (System.IO.Path.GetFileNameWithoutExtension(path).ToLowerInvariant().Contains("smoke"))
                    smoke = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            }
            foreach (var g in AssetDatabase.FindAssets("t:AudioClip", folders))
            {
                var path = AssetDatabase.GUIDToAssetPath(g);
                var n = System.IO.Path.GetFileNameWithoutExtension(path).ToLowerInvariant();
                if (n.Contains("engine")) engine = AssetDatabase.LoadAssetAtPath<AudioClip>(path);
                else if (n.Contains("screech") || n.Contains("skid")) screech = AssetDatabase.LoadAssetAtPath<AudioClip>(path);
            }

            EnsureFolder(FxMatDir);
            var smokeMat = ParticleMat(FxMatDir + "/TireSmoke.mat", new Color(0.9f, 0.9f, 0.9f, 0.5f));
            smokeMat.SetTexture("_BaseMap", SmokePuffTexture());
            var skidMat = ParticleMat(FxMatDir + "/TireSkid.mat", Color.white);
            EnsureFolder("Assets/_Game/Data");
            var set = AssetDatabase.LoadAssetAtPath<VehicleFxSet>(FxPath);
            if (set == null) { set = ScriptableObject.CreateInstance<VehicleFxSet>(); AssetDatabase.CreateAsset(set, FxPath); }
            set.smokePrefab = smoke; set.smokeMaterial = smokeMat;
            set.skidMaterial = skidMat;
            set.engineClip = engine; set.screechClip = screech;
            var grad = new Gradient();
            grad.SetKeys(new[] { new GradientColorKey(new Color(0.16f, 0.16f, 0.17f), 0f), new GradientColorKey(new Color(0.2f, 0.2f, 0.21f), 1f) },
                new[] { new GradientAlphaKey(0.38f, 0f), new GradientAlphaKey(0.28f, 0.75f), new GradientAlphaKey(0f, 1f) });
            set.skidColor = grad;
            set.skidWidth = 0.16f;
            set.skidTime = 10f;
            EditorUtility.SetDirty(set);
            Debug.Log($"[LevelSceneBuilder] efekt: duman {(smoke != null ? smoke.name : "yok")}, motor {(engine != null ? engine.name : "yok")}, lastik {(screech != null ? screech.name : "yok")}");
            return set;
        }

        /// <summary>Yumuşak kenarlı duman lekesi (radyal alfa, hafif gürültü).</summary>
        static Texture2D SmokePuffTexture()
        {
            const string path = FxMatDir + "/SmokePuff.png";
            const int N = 64;
            var tex = new Texture2D(N, N, TextureFormat.RGBA32, false);
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    float dx = (x + 0.5f) / N * 2f - 1f, dy = (y + 0.5f) / N * 2f - 1f;
                    float r = Mathf.Sqrt(dx * dx + dy * dy);
                    float a = Mathf.Clamp01(1f - r);
                    a = a * a * (3f - 2f * a);
                    a *= 0.85f + 0.15f * Mathf.PerlinNoise(x * 0.18f, y * 0.18f);
                    tex.SetPixel(x, y, new Color(1f, 1f, 1f, a));
                }
            tex.Apply();
            System.IO.File.WriteAllBytes(path, tex.EncodeToPNG());
            Object.DestroyImmediate(tex);
            AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
            if (AssetImporter.GetAtPath(path) is TextureImporter ti) { ti.alphaIsTransparency = true; ti.wrapMode = TextureWrapMode.Clamp; ti.SaveAndReimport(); }
            return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        }

        static Material ParticleMat(string path, Color color)
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null)
            {
                m = new Material(Shader.Find("Universal Render Pipeline/Particles/Unlit"));
                AssetDatabase.CreateAsset(m, path);
            }
            m.SetFloat("_Surface", 1f);
            m.SetFloat("_Blend", 0f);
            m.SetOverrideTag("RenderType", "Transparent");
            m.SetInt("_SrcBlend", (int)UnityEngine.Rendering.BlendMode.SrcAlpha);
            m.SetInt("_DstBlend", (int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            m.SetInt("_ZWrite", 0);
            m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            m.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
            m.SetColor("_BaseColor", color);
            // Çift yüzlü: yere yatık iz şeridinin üstten görünen yüzü "arka" yüz olabilir; tek yüzlüde hiç çizilmez.
            m.SetFloat("_Cull", (float)UnityEngine.Rendering.CullMode.Off);
            EditorUtility.SetDirty(m);
            return m;
        }

        static Material LitMat(string path, Color color, Texture tex)
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null)
            {
                m = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                AssetDatabase.CreateAsset(m, path);
            }
            m.SetColor("_BaseColor", color); m.color = color;
            m.SetTexture("_BaseMap", tex); m.mainTexture = tex;
            m.SetFloat("_Smoothness", 0.1f);
            EditorUtility.SetDirty(m);
            return m;
        }

        static void EnsureFolder(string path)
        {
            if (AssetDatabase.IsValidFolder(path)) return;
            var parent = System.IO.Path.GetDirectoryName(path).Replace("\\", "/");
            EnsureFolder(parent);
            AssetDatabase.CreateFolder(parent, System.IO.Path.GetFileName(path));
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

        static string[] FoldersFor(string[] folderKeys) =>
            AssetDatabase.GetSubFolders("Assets").Where(f => HasAny(System.IO.Path.GetFileName(f), folderKeys)).ToArray();

        /// <summary>
        /// Built-in render pipeline shader'ı kullanan paket malzemelerini URP/Lit'e çevirir (doku ve renk korunur).
        /// URP'de bu shader'lar çizilmez ve oyun build'inden ayıklanır; çevrilmezse nesneler görünmez olur.
        /// </summary>
        internal static int ConvertLegacyMaterials(string[] folderKeys)
        {
            var folders = FoldersFor(folderKeys);
            if (folders.Length == 0) return 0;
            var lit = Shader.Find("Universal Render Pipeline/Lit");
            if (lit == null) return 0;
            int n = 0;
            foreach (var g in AssetDatabase.FindAssets("t:Material", folders))
            {
                var m = AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(g));
                if (m == null || m.shader == null) continue;
                string sn = m.shader.name;
                if (sn.StartsWith("Universal Render Pipeline") || sn.StartsWith("Shader Graphs") || sn.StartsWith("TextMeshPro")) continue;
                var tex = m.HasProperty("_MainTex") ? m.GetTexture("_MainTex") : null;
                var col = m.HasProperty("_Color") ? m.GetColor("_Color") : Color.white;
                m.shader = lit;
                m.SetTexture("_BaseMap", tex);
                m.SetColor("_BaseColor", col);
                m.SetFloat("_Smoothness", 0.15f);
                EditorUtility.SetDirty(m);
                n++;
            }
            if (n > 0) AssetDatabase.SaveAssets();
            return n;
        }

        internal static List<GameObject> PrefabsIn(string[] folderKeys)
        {
            var folders = FoldersFor(folderKeys);
            if (folders.Length == 0) return new List<GameObject>();
            return AssetDatabase.FindAssets("t:Prefab", folders)
                .Select(g => AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath(g)))
                .Where(p => p != null && p.GetComponentsInChildren<Renderer>(true).Length > 0)
                .OrderBy(p => p.name).ToList();
        }

        static List<GameObject> Filter(List<GameObject> all, string[] include, string[] exclude) =>
            all.Where(p => HasAny(p.name, include) && (exclude == null || !HasAny(p.name, exclude))).ToList();

        static int Rank(string name)
        {
            string l = name.ToLowerInvariant();
            for (int i = 0; i < CarPreferred.Length; i++) if (l.Contains(CarPreferred[i])) return i;
            return CarPreferred.Length;
        }

        static bool HasAny(string s, string[] keys)
        {
            string l = s.ToLowerInvariant();
            return keys.Any(k => l.Contains(k));
        }

        /// <summary>Batchmode girişi: parçaları ve bölüm sahnesini üretir.</summary>
        public static void BuildAllBatch()
        {
            UiAssetBuilder.Build();
            GrayboxPieceFactory.Generate();
            Build();
            if (Application.isBatchMode) EditorApplication.Exit(0);
        }
    }
}
