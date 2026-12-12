using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Araç efektleri ve sesleri (VehicleFx kullanır): lastik dumanı prefab'ı, lastik izi malzemesi, motor ve lastik
    /// sesi. Kaynaklar PROMETEO paketinden gelir (LevelSceneBuilder doldurur; URP için duman/iz malzemeleri ayrıca üretilir).
    /// </summary>
    [CreateAssetMenu(menuName = "Apex Brake/Vehicle Fx Set")]
    public sealed class VehicleFxSet : ScriptableObject
    {
        [Header("Duman")]
        public GameObject smokePrefab;
        public Material smokeMaterial;
        [Tooltip("Duman parçacıkları kameraya dönük yumuşak sprite olarak çizilir (paketin küre meshi yerine)")]
        public bool smokeBillboard = true;
        [Tooltip("Paket dumanının boyut ve ömür çarpanı (sprite olarak çizilince küçük kalmasın)")]
        public float smokeSize = 3f, smokeLifetime = 1.6f;
        [Tooltip("Tam kaymada teker başına saniyede duman parçacığı")]
        public float smokeRate = 45f;

        [Header("Iz")]
        public Material skidMaterial;
        public float skidWidth = 0.16f;
        [Tooltip("İzin yolda kalma süresi (sn)")]
        public float skidTime = 8f;
        public Gradient skidColor;

        [Header("Ses")]
        public AudioClip engineClip;
        public AudioClip screechClip;
        [Tooltip("Rölantide ve devir sınırında motor sesi perdesi")]
        public float pitchIdle = 0.7f, pitchMax = 1.9f;
        public float playerEngineVolume = 0.55f, botEngineVolume = 0.35f, screechVolume = 0.5f;

        [Header("Kayma esikleri")]
        [Tooltip("Yanal kayma (WheelHit.sidewaysSlip) bu değerden itibaren iz/duman; tam etki için slipFull")]
        public float sideSlipStart = 0.28f, sideSlipFull = 0.6f;
        [Tooltip("Boyuna kayma (patinaj / kilit) eşikleri")]
        public float forwardSlipStart = 0.45f, forwardSlipFull = 0.9f;
    }
}
