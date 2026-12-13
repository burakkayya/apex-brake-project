using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using ApexBrake.Racing;
using ApexBrake.UI;

namespace ApexBrake.Editor
{
    /// <summary>Akış sahneleri: Boot (kaydı yükler, dili uygular, ana ekrana geçer) ve Main (garaj: dönen platformda araç + ana ekran arayüzü).</summary>
    public static class FlowSceneBuilder
    {
        public const string BootPath = "Assets/_Game/Scenes/Boot.unity";
        public const string MainPath = "Assets/_Game/Scenes/Main.unity";

        public static void BuildBoot()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var cam = new GameObject("Main Camera") { tag = "MainCamera" }.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.03f, 0.04f, 0.13f);
            cam.gameObject.AddComponent<UniversalAdditionalCameraData>();
            new GameObject("Boot").AddComponent<BootLoader>();
            EditorSceneManager.SaveScene(scene, BootPath);
        }

        public static void BuildMain(CarModelLibrary carModels)
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            // Stüdyo ışığı: önden yumuşak gölgeli ana ışık, arkadan soğuk kenar ışığı, tepeden aracın altına ışık havuzu (spot).
            var light = new GameObject("Key").AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.05f;
            light.color = new Color(1f, 0.97f, 0.92f);
            light.shadows = LightShadows.Soft;
            light.shadowStrength = 0.85f;
            light.transform.rotation = Quaternion.Euler(52f, -28f, 0f);
            var rim = new GameObject("Rim").AddComponent<Light>();
            rim.type = LightType.Directional;
            rim.intensity = 0.75f;
            rim.color = new Color(0.62f, 0.76f, 1f);
            rim.shadows = LightShadows.None;
            rim.transform.rotation = Quaternion.Euler(18f, 160f, 0f);
            var spot = new GameObject("Spot").AddComponent<Light>();
            spot.type = LightType.Spot;
            spot.range = 16f;
            spot.spotAngle = 58f;
            spot.innerSpotAngle = 20f;
            spot.intensity = 9f;
            spot.color = new Color(1f, 0.96f, 0.9f);
            spot.shadows = LightShadows.None;
            spot.transform.position = new Vector3(0f, 8f, -0.5f);
            spot.transform.rotation = Quaternion.Euler(88f, 0f, 0f);
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.34f, 0.39f, 0.48f);
            RenderSettings.ambientEquatorColor = new Color(0.18f, 0.2f, 0.26f);
            RenderSettings.ambientGroundColor = new Color(0.06f, 0.06f, 0.08f);
            // sonsuz stüdyo: zemin uzakta sis rengine (fonun ufuk rengi) karışır
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = new Color(0.075f, 0.094f, 0.13f);
            RenderSettings.fogStartDistance = 8f;
            RenderSettings.fogEndDistance = 55f;

            var camGo = new GameObject("Main Camera") { tag = "MainCamera" };
            var cam = camGo.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.047f, 0.063f, 0.1f);
            cam.fieldOfView = 40f;
            camGo.AddComponent<AudioListener>();
            camGo.AddComponent<UniversalAdditionalCameraData>();
            var camData = camGo.GetComponent<UniversalAdditionalCameraData>();
            camData.renderPostProcessing = true;
            camData.antialiasing = AntialiasingMode.FastApproximateAntialiasing;
            var volGo = new GameObject("Global Volume");
            var vol = volGo.AddComponent<UnityEngine.Rendering.Volume>();
            vol.isGlobal = true;
            vol.sharedProfile = LevelSceneBuilder.CityVolumeProfile();
            camGo.transform.position = new Vector3(0f, 2.7f, -11.6f);
            camGo.transform.LookAt(new Vector3(0f, 0.15f, 0f));

            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.name = "Floor";
            floor.transform.localScale = new Vector3(16f, 1f, 16f);
            var floorMat = Mat("Garage_Floor", new Color(0.085f, 0.1f, 0.13f));
            floorMat.SetFloat("_Smoothness", 0.55f);
            EditorUtility.SetDirty(floorMat);
            floor.GetComponent<Renderer>().sharedMaterial = floorMat;
            var table = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            table.name = "Turntable";
            Object.DestroyImmediate(table.GetComponent<Collider>());
            table.transform.position = new Vector3(0f, 0.05f, 0f);
            table.transform.localScale = new Vector3(5.0f, 0.05f, 5.0f);
            var tableMat = Mat("Garage_Turntable", new Color(0.13f, 0.15f, 0.19f));
            tableMat.SetFloat("_Smoothness", 0.6f);
            EditorUtility.SetDirty(tableMat);
            table.GetComponent<Renderer>().sharedMaterial = tableMat;
            // platformun kenarında ince, sarı ışıklı çizgi (vurgu rengi)
            var ring = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            ring.name = "TurntableRing";
            Object.DestroyImmediate(ring.GetComponent<Collider>());
            ring.transform.position = new Vector3(0f, 0.04f, 0f);
            ring.transform.localScale = new Vector3(5.06f, 0.04f, 5.06f);
            var accent = new Color(0.86f, 0.72f, 0.2f);   // sönük vurgu: yazının arkasından geçtiğinde göz yormasın
            var ringMat = Mat("Garage_Ring", accent);
            ringMat.EnableKeyword("_EMISSION");
            ringMat.SetColor("_EmissionColor", accent * 0.32f);
            ringMat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
            EditorUtility.SetDirty(ringMat);
            ring.GetComponent<Renderer>().sharedMaterial = ringMat;
            var pivot = new GameObject("CarPivot").transform;
            pivot.position = new Vector3(0f, 0.1f, 0f);
            pivot.rotation = Quaternion.Euler(0f, 210f, 0f);

            var display = new GameObject("Garage").AddComponent<GarageCarDisplay>();
            display.carModels = carModels;
            display.turntable = pivot;

            var screen = new GameObject("MainScreen").AddComponent<MainScreen>();
            screen.garage = display;
            EditorSceneManager.SaveScene(scene, MainPath);
        }

        static Material Mat(string name, Color c)
        {
            string path = "Assets/_Game/Materials/" + name + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null)
            {
                m = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                AssetDatabase.CreateAsset(m, path);
            }
            m.SetColor("_BaseColor", c); m.color = c;
            m.SetFloat("_Smoothness", 0.35f);
            EditorUtility.SetDirty(m);
            return m;
        }
    }
}
