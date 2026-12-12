using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Araç sınıfı kimliği (ApexBrake.Game.CarClasses) → görsel model ve boya tohumu (gövde renginin palet dokusundaki
    /// yeri). LevelSceneBuilder paket prefab'larından doldurur; paket projede yoksa girdiler boştur ve araçlar kutu kalır.
    /// </summary>
    [CreateAssetMenu(menuName = "Apex Brake/Car Model Library")]
    public sealed class CarModelLibrary : ScriptableObject
    {
        [System.Serializable]
        public sealed class Entry
        {
            public string classId;
            public GameObject prefab;
            public Vector2 paintSeedUv;
            public float yaw;
        }

        public List<Entry> entries = new List<Entry>();

        public Entry Find(string classId)
        {
            foreach (var e in entries) if (e != null && e.classId == classId && e.prefab != null) return e;
            return null;
        }
    }
}
