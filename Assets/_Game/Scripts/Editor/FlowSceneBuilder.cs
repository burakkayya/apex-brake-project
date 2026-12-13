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

            var light = new GameObject("Sun").AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.25f;
            light.shadows = LightShadows.Soft;
            light.transform.rotation = Quaternion.Euler(45f, -35f, 0f);
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.55f, 0.62f, 0.75f);
            RenderSettings.ambientEquatorColor = new Color(0.35f, 0.38f, 0.45f);
            RenderSettings.ambientGroundColor = new Color(0.15f, 0.15f, 0.18f);

            var camGo = new GameObject("Main Camera") { tag = "MainCamera" };
            var cam = camGo.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.03f, 0.04f, 0.13f);
            cam.fieldOfView = 42f;
            camGo.AddComponent<AudioListener>();
            camGo.AddComponent<UniversalAdditionalCameraData>();
            var camData = camGo.GetComponent<UniversalAdditionalCameraData>();
            camData.renderPostProcessing = true;
            camData.antialiasing = AntialiasingMode.FastApproximateAntialiasing;
            var volGo = new GameObject("Global Volume");
            var vol = volGo.AddComponent<UnityEngine.Rendering.Volume>();
            vol.isGlobal = true;
            vol.sharedProfile = LevelSceneBuilder.CityVolumeProfile();
            camGo.transform.position = new Vector3(0f, 3.4f, -11.5f);
            camGo.transform.LookAt(new Vector3(0f, -0.15f, 0f));

            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.name = "Floor";
            floor.transform.localScale = new Vector3(6f, 1f, 6f);
            floor.GetComponent<Renderer>().sharedMaterial = Mat("Garage_Floor", new Color(0.05f, 0.06f, 0.17f));
            var table = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            table.name = "Turntable";
            Object.DestroyImmediate(table.GetComponent<Collider>());
            table.transform.position = new Vector3(0f, 0.05f, 0f);
            table.transform.localScale = new Vector3(6.2f, 0.05f, 6.2f);
            table.GetComponent<Renderer>().sharedMaterial = Mat("Garage_Turntable", new Color(0.16f, 0.15f, 0.36f));
            // platformun kenarında turuncu ışıklı halka
            var ring = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            ring.name = "TurntableRing";
            Object.DestroyImmediate(ring.GetComponent<Collider>());
            ring.transform.position = new Vector3(0f, 0.03f, 0f);
            ring.transform.localScale = new Vector3(6.6f, 0.03f, 6.6f);
            var ringMat = Mat("Garage_Ring", new Color(1f, 0.42f, 0.08f));
            ringMat.EnableKeyword("_EMISSION");
            ringMat.SetColor("_EmissionColor", new Color(1f, 0.42f, 0.08f) * 2.2f);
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
