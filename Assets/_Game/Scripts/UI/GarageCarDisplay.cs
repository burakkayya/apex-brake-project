using UnityEngine;
using ApexBrake.Game;
using ApexBrake.Racing;

namespace ApexBrake.UI
{
    /// <summary>
    /// Ana ekrandaki araç: seçili bölümün sınıf modelinin yalnızca görsel kopyası (oyuncu rengine boyalı), yavaş dönen platformda.
    /// Paket yoksa basit bir kutu araç gösterilir.
    /// </summary>
    public sealed class GarageCarDisplay : MonoBehaviour
    {
        public CarModelLibrary carModels;
        public Transform turntable;
        public float spinDegPerSec = 18f;
        public float carLength = 4.4f;

        GameObject _car;
        string _shown;

        public string ShownClassId => _shown;

        public void Show(CarClass cls)
        {
            if (cls == null || cls.Id == _shown) return;
            _shown = cls.Id;
            if (_car != null) Destroy(_car);
            var parent = turntable != null ? turntable : transform;
            var entry = carModels != null ? carModels.Find(cls.Id) : null;
            if (entry != null)
            {
                _car = Instantiate(entry.prefab, parent);
                foreach (var c in _car.GetComponentsInChildren<Collider>(true)) Destroy(c);
                foreach (var rb in _car.GetComponentsInChildren<Rigidbody>(true)) Destroy(rb);
                foreach (var mb in _car.GetComponentsInChildren<MonoBehaviour>(true)) Destroy(mb);
                CarPaint.Apply(_car, entry.paintSeedUv, RaceManager.RacerColor(RaceManager.PlayerIndex));
            }
            else
            {
                _car = GameObject.CreatePrimitive(PrimitiveType.Cube);
                _car.transform.SetParent(parent, false);
                _car.transform.localScale = new Vector3(1.8f, 0.8f, 4.1f);
                var r = _car.GetComponent<Renderer>();
                r.material.color = RaceManager.RacerColor(RaceManager.PlayerIndex);
            }
            _car.name = "GarageCar_" + cls.Id;
            Fit();
        }

        void Fit()
        {
            var rs = _car.GetComponentsInChildren<Renderer>();
            if (rs.Length == 0) return;
            _car.transform.localPosition = Vector3.zero;
            _car.transform.localRotation = Quaternion.identity;
            var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
            float s = carLength / Mathf.Max(0.01f, Mathf.Max(b.size.x, b.size.z));
            _car.transform.localScale *= s;
            b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
            var parent = _car.transform.parent;
            var c = parent.InverseTransformPoint(b.center);
            float minY = parent.InverseTransformPoint(new Vector3(b.center.x, b.min.y, b.center.z)).y;
            _car.transform.localPosition -= new Vector3(c.x, minY, c.z);
        }

        void Update()
        {
            var t = turntable != null ? turntable : transform;
            t.Rotate(0f, spinDegPerSec * Time.deltaTime, 0f, Space.World);
        }
    }
}
