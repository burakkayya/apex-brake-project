using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using ApexBrake.Racing;
using ApexBrake.Track;

namespace ApexBrake.Editor
{
    /// <summary>
    /// Yarış sahnesi (Race): pist LevelCatalog'dan (PieceLibrary ile) kurulur; çevre, gök ve arabalar çalışma anında dünyanın
    /// paketinden gelir (Resources/Dunya, DunyaYonetici).
    /// </summary>
    public static class LevelSceneBuilder
    {
        public const string ScenePath = "Assets/_Game/Scenes/Race.unity";
        const string OldScenePath = "Assets/_Game/Scenes/Race_Levels.unity";
        const string LibraryPath = "Assets/_Game/Data/Pieces/PieceLibrary.asset";

        const string FxPath = "Assets/_Game/Data/VehicleFx.asset";
        const string FxMatDir = "Assets/_Game/Materials/Fx";

        [MenuItem("Apex Brake/Bölümler/Sahneyi Üret")]
        public static void Build()
        {
            if (AssetDatabase.LoadAssetAtPath<PieceLibrary>(LibraryPath) == null) GrayboxPieceFactory.Generate();
            var library = AssetDatabase.LoadAssetAtPath<PieceLibrary>(LibraryPath);

            var fxSet = BuildFxSet();
            SesYapimi.Uret();

            GrayboxSceneBuilder.BuildScene(ScenePath, (builder, race, safe) =>
            {
                builder.library = library;
                builder.world = 1;
                builder.level = 1;

                // Görünüm dünyanın paketinden gelir (Resources/Dunya): zemin, modeller, gök, ışık, arabalar.
                var dunya = race.gameObject.AddComponent<ApexBrake.Dunya.DunyaYonetici>();
                dunya.race = race; dunya.track = builder;
                dunya.gunes = Object.FindAnyObjectByType<Light>(); dunya.kamera = Object.FindAnyObjectByType<Camera>();

                race.fx = fxSet;

                // Sahnede varsayılan yazı tipi; tema yazı tipi (dinamik TMP varlığı) çalışma anında uygulanır (RaceSession) —
                // dinamik yazı tipine sahneden başvurmak oyuncu derlemesinde sahne dosyasını bozuyordu.
                var label = GrayboxSceneBuilder.Text("Level", safe, new Vector2(0.5f, 1), new Vector2(0.5f, 1), new Vector2(0, -35),
                    new Vector2(420, 90), 60, TMPro.TextAlignmentOptions.Center);
                label.color = new Color(1f, 1f, 1f, 0.95f);

                ApplyWorldLook();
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
            FlowSceneBuilder.BuildMain();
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

        /// <summary>Dünya görünümü: ışık, gök, sis ve renk düzeltme Dunya gölgelendiricilerindedir; sahnede yalnız gölge veren güneş kalır, son işleme kapalıdır.</summary>
        static void ApplyWorldLook()
        {
            var light = Object.FindAnyObjectByType<Light>();
            if (light != null) { light.color = Color.white; light.intensity = 1f; light.shadowStrength = 1f; light.shadows = LightShadows.Soft; }
            RenderSettings.skybox = null; RenderSettings.fog = false; RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            var cam = Object.FindAnyObjectByType<Camera>();
            if (cam != null)
            {
                cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Color.black; cam.farClipPlane = 4200f; cam.allowHDR = false;
                var data = cam.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
                if (data != null) { data.renderPostProcessing = false; data.antialiasing = UnityEngine.Rendering.Universal.AntialiasingMode.None; }
            }
            var vol = Object.FindAnyObjectByType<UnityEngine.Rendering.Volume>();
            if (vol != null) Object.DestroyImmediate(vol.gameObject);
        }

        /// <summary>Araç efektleri: lastik dumanı ve iz malzemesi.</summary>
        static VehicleFxSet BuildFxSet()
        {
            EnsureFolder(FxMatDir);
            var smokeMat = AssetDatabase.LoadAssetAtPath<Material>(FxMatDir + "/Duman.mat");
            if (smokeMat == null) { smokeMat = new Material(Shader.Find("ApexBrake/Dunya/Duman")); AssetDatabase.CreateAsset(smokeMat, FxMatDir + "/Duman.mat"); }
            var smoke = SmokePrefab(smokeMat);
            var skidMat = ParticleMat(FxMatDir + "/TireSkid.mat", Color.white);
            EnsureFolder("Assets/_Game/Data");
            var set = AssetDatabase.LoadAssetAtPath<VehicleFxSet>(FxPath);
            if (set == null) { set = ScriptableObject.CreateInstance<VehicleFxSet>(); AssetDatabase.CreateAsset(set, FxPath); }
            set.smokePrefab = smoke; set.smokeMaterial = smokeMat; set.smokeSize = 1f; set.smokeLifetime = 1f; set.smokeRate = 30f; set.smokeBillboard = true;
            set.skidMaterial = skidMat;
            var ses = ScriptableObject.CreateInstance<VehicleFxSet>(); set.pitchIdle = ses.pitchIdle; set.pitchMax = ses.pitchMax; Object.DestroyImmediate(ses);
            var grad = new Gradient();
            grad.SetKeys(new[] { new GradientColorKey(new Color(0.16f, 0.16f, 0.17f), 0f), new GradientColorKey(new Color(0.2f, 0.2f, 0.21f), 1f) },
                new[] { new GradientAlphaKey(0.38f, 0f), new GradientAlphaKey(0.28f, 0.75f), new GradientAlphaKey(0f, 1f) });
            set.skidColor = grad;
            set.skidWidth = 0.16f;
            set.skidTime = 10f;
            EditorUtility.SetDirty(set);
            return set;
        }

        /// <summary>Lastik dumanı: yerden kalkıp açılan, büyüyüp dağılan öbekler.</summary>
        static GameObject SmokePrefab(Material mat)
        {
            var go = new GameObject("Duman");
            var ps = go.AddComponent<ParticleSystem>(); ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var m = ps.main; m.loop = true; m.simulationSpace = ParticleSystemSimulationSpace.World; m.maxParticles = 60;
            m.startLifetime = new ParticleSystem.MinMaxCurve(0.55f, 1.0f); m.startSpeed = new ParticleSystem.MinMaxCurve(0.3f, 1.1f);
            m.startSize = new ParticleSystem.MinMaxCurve(0.45f, 0.85f); m.gravityModifier = -0.04f;
            var sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Cone; sh.angle = 34f; sh.radius = 0.10f; sh.rotation = new Vector3(-90f, 0f, 0f);
            var sz = ps.sizeOverLifetime; sz.enabled = true; sz.size = new ParticleSystem.MinMaxCurve(1f, new AnimationCurve(new Keyframe(0f, 0.45f, 0f, 3.2f), new Keyframe(1f, 2.3f, 0.6f, 0f)));
            var gr = new Gradient();
            gr.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) }, new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(0.55f, 0.12f), new GradientAlphaKey(0.26f, 0.5f), new GradientAlphaKey(0f, 1f) });
            var cl = ps.colorOverLifetime; cl.enabled = true; cl.color = gr;
            var r = go.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = mat; r.renderMode = ParticleSystemRenderMode.Billboard; r.pivot = new Vector3(0f, 0.40f, 0f);   // öbek yerin üstünde durur, yol onu kesmez
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off;
            const string path = FxMatDir + "/Duman.prefab";
            var p = PrefabUtility.SaveAsPrefabAsset(go, path); Object.DestroyImmediate(go); return p;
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

        static void EnsureFolder(string path)
        {
            if (AssetDatabase.IsValidFolder(path)) return;
            var parent = System.IO.Path.GetDirectoryName(path).Replace("\\", "/");
            EnsureFolder(parent);
            AssetDatabase.CreateFolder(parent, System.IO.Path.GetFileName(path));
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
