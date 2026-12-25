using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using ApexBrake.Racing;
using ApexBrake.UI;

namespace ApexBrake.Editor
{
    /// <summary>Akış sahneleri: Boot (kaydı yükler, dili uygular, ana ekrana geçer) ve Main (garaj manzarası, araba, ana ekran arayüzü).</summary>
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

        /// <summary>Ana ekran: manzara resmi, arabanın ışığı ve kamerası çalışma anında <see cref="GarageCarDisplay"/> tarafından kurulur.</summary>
        public static void BuildMain()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var gunes = new GameObject("Gunes").AddComponent<Light>(); gunes.type = LightType.Directional; gunes.intensity = 1f; gunes.shadows = LightShadows.Soft; gunes.gameObject.AddComponent<UniversalAdditionalLightData>();
            var cam = new GameObject("Main Camera") { tag = "MainCamera" }.AddComponent<Camera>(); cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0.063f, 0.11f, 0.243f); cam.farClipPlane = 80f; cam.gameObject.AddComponent<AudioListener>();
            var kd = cam.gameObject.AddComponent<UniversalAdditionalCameraData>(); kd.renderPostProcessing = false; kd.antialiasing = AntialiasingMode.None;
            var garaj = new GameObject("Garage").AddComponent<GarageCarDisplay>(); garaj.gunes = gunes; garaj.kamera = cam;
            new GameObject("MainScreen").AddComponent<MainScreen>().garage = garaj;
            EditorSceneManager.SaveScene(scene, MainPath);
        }
    }
}
