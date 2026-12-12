using System.Collections;
using System.Linq;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using ApexBrake.Racing;

namespace ApexBrake.Tests.PlayMode
{
    /// <summary>Araç kaplaması: modelin lastikleri fizik tekerleklerinin görsel tutucularına taşınır ve çapı eşitlenir.</summary>
    public sealed class CarSkinTests
    {
        GameObject _car, _skin;
        VehicleConfig _cfg;

        [TearDown]
        public void TearDown()
        {
            if (_car != null) Object.DestroyImmediate(_car);
            if (_skin != null) Object.DestroyImmediate(_skin);
            if (_cfg != null) Object.DestroyImmediate(_cfg);
        }

        static GameObject Prim(PrimitiveType t, string name, Transform parent, Vector3 pos, Vector3 scale, Quaternion rot)
        {
            var go = GameObject.CreatePrimitive(t);
            go.name = name;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = pos; go.transform.localScale = scale; go.transform.localRotation = rot;
            return go;
        }

        /// <summary>Gövde + 4 lastik (yarıçapı 0,5 m, gövdeye göre 2× büyük model).</summary>
        GameObject FakeSkin()
        {
            var root = new GameObject("FakeCar");
            root.transform.position = new Vector3(0f, -500f, 0f);   // kaynak model sahnede araçtan uzakta dursun
            Prim(PrimitiveType.Cube, "Body", root.transform, new Vector3(0f, 1.4f, 0f), new Vector3(4f, 1.6f, 9f), Quaternion.identity);
            var axle = Quaternion.Euler(0f, 0f, 90f);
            string[] names = { "FakeCar FL Tire", "FakeCar FR Tire", "FakeCar BL Tire", "FakeCar BR Tire" };
            for (int i = 0; i < 4; i++)
            {
                float x = i % 2 == 0 ? -1.8f : 1.8f, z = i < 2 ? 3f : -3f;
                Prim(PrimitiveType.Cylinder, names[i], root.transform, new Vector3(x, 1f, z), new Vector3(2f, 0.25f, 2f), axle);
            }
            return root;
        }

        [UnityTest]
        public IEnumerator Apply_MovesModelTiresOntoPhysicsWheels()
        {
            _cfg = ScriptableObject.CreateInstance<VehicleConfig>();
            var motor = VehicleBuilder.Create(_cfg, Color.red, "SkinCar");
            _car = motor.gameObject;
            _skin = FakeSkin();
            CarSkin.Apply(motor, _skin);
            yield return new WaitForFixedUpdate();

            for (int i = 0; i < 4; i++)
            {
                var holder = motor.WheelVisual(i);
                Assert.IsNotNull(holder, $"tutucu {i}");
                var tire = holder.Cast<Transform>().FirstOrDefault(t => t.name.StartsWith(CarSkin.TirePrefix));
                Assert.IsNotNull(tire, $"tekerlek {i} modelin lastiğini taşımalı");
                bool left = i % 2 == 0, front = i < 2;
                StringAssert.Contains(front ? (left ? "FL" : "FR") : (left ? "BL" : "BR"), tire.name, $"tekerlek {i} doğru köşe");
                var tr = tire.GetComponent<Renderer>();
                Assert.IsTrue(tr.enabled, "model lastiği görünür");
                Assert.AreEqual(_cfg.wheelRadius * 2f, tr.bounds.size.y, 0.05f, "çap fizik tekerleğine eşit");
                Assert.Less(Vector3.Distance(tr.bounds.center, holder.position), 0.05f, "merkez tutucuda");
                foreach (var r in holder.GetComponentsInChildren<Renderer>(true))
                    if (!r.transform.IsChildOf(tire)) Assert.IsFalse(r.enabled, "kutu tekerlek gizli");
            }

            // Yeniden uygulama eski lastikleri bırakmaz.
            CarSkin.Apply(motor, _skin);
            for (int i = 0; i < 4; i++)
                Assert.AreEqual(1, motor.WheelVisual(i).Cast<Transform>().Count(t => t.name.StartsWith(CarSkin.TirePrefix)), $"tekerlek {i}");
        }
    }
}
