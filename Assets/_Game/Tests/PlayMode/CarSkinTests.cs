using System.Collections;
using System.Linq;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using ApexBrake.Racing;

namespace ApexBrake.Tests.PlayMode
{
    /// <summary>
    /// Araç kaplaması: modelin lastikleri modeldeki yerlerinde kalır (fizik tekerinin yatay konumuna taşınmaz), yere
    /// değer, direksiyonla döner ve fizik tekerinin süspansiyon hareketini izler; kutu tekerlekler gizlenir; boya uygulanır.
    /// </summary>
    public sealed class CarSkinTests
    {
        GameObject _car, _skin;
        VehicleConfig _cfg;
        Texture2D _tex;
        Material _mat;

        [TearDown]
        public void TearDown()
        {
            if (_car != null) Object.DestroyImmediate(_car);
            if (_skin != null) Object.DestroyImmediate(_skin);
            if (_cfg != null) Object.DestroyImmediate(_cfg);
            if (_tex != null) Object.DestroyImmediate(_tex);
            if (_mat != null) Object.DestroyImmediate(_mat);
        }

        static GameObject Prim(PrimitiveType t, string name, Transform parent, Vector3 pos, Vector3 scale, Quaternion rot)
        {
            var go = GameObject.CreatePrimitive(t);
            go.name = name;
            Object.DestroyImmediate(go.GetComponent<Collider>());
            go.transform.SetParent(parent, false);
            go.transform.localPosition = pos; go.transform.localScale = scale; go.transform.localRotation = rot;
            return go;
        }

        /// <summary>Gövde + 4 lastik; model fizik aracından 2× büyük ve aks aralığı farklı (ön 3,4 m, arka −2,6 m).</summary>
        GameObject FakeSkin(Material bodyMat)
        {
            var root = new GameObject("FakeCar");
            root.transform.position = new Vector3(0f, -500f, 0f);
            var body = Prim(PrimitiveType.Cube, "Body", root.transform, new Vector3(0f, 1.6f, 0f), new Vector3(4f, 1.6f, 9f), Quaternion.identity);
            if (bodyMat != null) body.GetComponent<Renderer>().sharedMaterial = bodyMat;
            var axle = Quaternion.Euler(0f, 0f, 90f);
            string[] names = { "FakeCar FL Tire", "FakeCar FR Tire", "FakeCar BL Tire", "FakeCar BR Tire" };
            for (int i = 0; i < 4; i++)
            {
                float x = i % 2 == 0 ? -1.8f : 1.8f, z = i < 2 ? 3.4f : -2.6f;
                Prim(PrimitiveType.Cylinder, names[i], root.transform, new Vector3(x, 0.8f, z), new Vector3(1.6f, 0.25f, 1.6f), axle);
            }
            return root;
        }

        VehicleMotor NewCar()
        {
            _cfg = ScriptableObject.CreateInstance<VehicleConfig>();
            var motor = VehicleBuilder.Create(_cfg, Color.red, "SkinCar");
            _car = motor.gameObject;
            motor.Body.isKinematic = true;          // test: araç yerinde dursun
            return motor;
        }

        [UnityTest]
        public IEnumerator Apply_TiresStayInModelArches_TouchGround_FollowSteer()
        {
            var motor = NewCar();
            _skin = FakeSkin(null);
            CarSkin.Apply(motor, _skin);
            var wheels = motor.GetComponent<SkinWheels>();
            Assert.IsNotNull(wheels, "SkinWheels eklenmeli");
            var root = motor.transform;
            float scale = _cfg.bodySize.z * 1.08f / 9f;

            for (int i = 0; i < 4; i++)
            {
                var pivot = wheels.Pivot(i);
                Assert.IsNotNull(pivot, $"pivot {i}");
                Assert.AreEqual(CarSkin.BodyName, pivot.parent.name, "lastikler drift gövdesinin altında");
                Assert.AreSame(root, pivot.parent.parent);
                var tire = pivot.Cast<Transform>().Single();
                bool left = i % 2 == 0, front = i < 2;
                StringAssert.Contains(front ? (left ? "FL" : "FR") : (left ? "BL" : "BR"), tire.name, $"tekerlek {i} doğru köşe");
                var r = tire.GetComponent<Renderer>();
                Assert.IsTrue(r.enabled, "model lastiği görünür");
                var lc = root.InverseTransformPoint(r.bounds.center);
                Assert.AreEqual((front ? 3.4f : -2.6f) * scale, lc.z, 0.05f, "modeldeki aks konumu (fizik tekerine taşınmaz)");
                Assert.AreEqual(0f, lc.y - r.bounds.extents.y, 0.03f, "lastiğin altı yerde");
                foreach (var hr in motor.WheelVisual(i).GetComponentsInChildren<Renderer>(true)) Assert.IsFalse(hr.enabled, "kutu tekerlek gizli");
            }

            motor.Wheels[0].steerAngle = 20f;
            yield return null;
            Assert.AreEqual(20f, Mathf.DeltaAngle(0f, wheels.Pivot(0).localEulerAngles.y), 0.5f, "ön lastik direksiyonla döner");
            Assert.AreEqual(0f, Mathf.DeltaAngle(0f, wheels.Pivot(2).localEulerAngles.y), 0.5f, "arka lastik dönmez");

            // Yeniden uygulama eski gövde ve lastikleri bırakmaz.
            CarSkin.Apply(motor, _skin);
            Assert.AreEqual(4, root.GetComponentsInChildren<Transform>(true).Count(t => t.name.StartsWith(CarSkin.TirePrefix)));
            Assert.AreEqual(1, root.Cast<Transform>().Count(t => t.name == CarSkin.BodyName));
        }

        [UnityTest]
        public IEnumerator BrakeLights_SitOnModelRear_AndFollowIt_AndSurviveReapply()
        {
            var motor = NewCar();
            _skin = FakeSkin(null);
            CarSkin.Apply(motor, _skin);
            var root = motor.transform;
            var body = root.Find(CarSkin.BodyName);
            float scale = _cfg.bodySize.z * 1.08f / 9f;
            foreach (var n in new[] { "BrakeLightL", "BrakeLightR" })
            {
                var l = body.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == n);
                Assert.IsNotNull(l, n + " modele bağlı");
                var lp = root.InverseTransformPoint(l.position);
                Assert.AreEqual(-4.5f * scale, lp.z, 0.1f, n + " modelin arka yüzünde");
                Assert.AreEqual(n.EndsWith("L") ? -1f : 1f, Mathf.Sign(lp.x), n + " doğru yanda");
            }
            CarSkin.Apply(motor, _skin);
            Assert.AreEqual(2, root.GetComponentsInChildren<Transform>(true).Count(t => t.name.StartsWith("BrakeLight")), "yeniden uygulamada kaybolmaz/çoğalmaz");
            yield return null;
        }

        [UnityTest]
        public IEnumerator SpinRate_IsCapped_ToAvoidWagonWheel()
        {
            var motor = NewCar();
            _skin = FakeSkin(null);
            CarSkin.Apply(motor, _skin);
            var wheels = motor.GetComponent<SkinWheels>();
            var before = wheels.Pivot(2).localRotation;
            yield return null;
            float step = Quaternion.Angle(before, wheels.Pivot(2).localRotation);
            Assert.LessOrEqual(step, wheels.maxSpinDegPerSec * Time.deltaTime + 0.5f);
        }

        /// <summary>Aynalar gövdeden geniş olsa da lastiğin dış yüzü kendi çamurluğunun hemen içinde kalır.</summary>
        [UnityTest]
        public IEnumerator ScaledSkin_TiresSitJustInsideTheirFenders_NotAtTheMirrors([Values(0.85f, 0.95f)] float tireX)
        {
            var motor = NewCar();
            _skin = new GameObject("RealCar"); _skin.transform.position = new Vector3(0f, -500f, 0f);
            string[] names = { "Tire FL", "Tire FR", "Tire RL", "Tire RR" };
            for (int i = 0; i < 4; i++)
            {
                float s = i % 2 == 0 ? -1f : 1f, z = i < 2 ? 1.3f : -1.3f;
                Prim(PrimitiveType.Cylinder, names[i], _skin.transform, new Vector3(s * tireX, 0.35f, z), new Vector3(0.7f, 0.1f, 0.7f), Quaternion.Euler(0f, 0f, 90f));
                Prim(PrimitiveType.Cube, "Fender" + i, _skin.transform, new Vector3(s * 0.95f, 0.75f, z), new Vector3(0.1f, 0.3f, 0.6f), Quaternion.identity);
                if (i < 2) Prim(PrimitiveType.Cube, "Mirror" + i, _skin.transform, new Vector3(s * 1.15f, 1.1f, 0.5f), new Vector3(0.1f, 0.1f, 0.1f), Quaternion.identity);
            }
            CarSkin.ApplyScaled(motor, _skin, 1f);
            yield return null;
            var wheels = motor.GetComponent<SkinWheels>();
            for (int i = 0; i < 4; i++)
                Assert.AreEqual(1f - CarSkin.FenderInset, Mathf.Abs(motor.transform.InverseTransformPoint(wheels.Pivot(i).position).x) + 0.1f, 0.004f, "lastik " + i);
        }

        [UnityTest]
        public IEnumerator Paint_RecolorsSeedRegionOnly()
        {
            // 4×4 palet: sol yarı mavi (gövde), sağ yarı gri.
            _tex = new Texture2D(4, 4, TextureFormat.RGBA32, false);
            var px = new Color32[16];
            for (int i = 0; i < 16; i++) px[i] = (i % 4) < 2 ? new Color32(30, 60, 200, 255) : new Color32(128, 128, 128, 255);
            _tex.SetPixels32(px); _tex.Apply();
            _mat = new Material(Shader.Find("Universal Render Pipeline/Lit"));
            _mat.SetTexture("_BaseMap", _tex);
            var motor = NewCar();
            _skin = FakeSkin(_mat);
            CarSkin.Apply(motor, _skin, 0f, Color.red, new Vector2(0.1f, 0.1f));
            yield return null;
            var body = motor.transform.Find(CarSkin.BodyName + "/" + CarSkin.SkinName + "/Body").GetComponent<Renderer>();
            var painted = body.sharedMaterial.GetTexture("_BaseMap") as Texture2D;
            Assert.IsNotNull(painted);
            Assert.AreNotSame(_tex, painted);
            var p = painted.GetPixels32();
            Assert.Greater(p[0].r, 150); Assert.Less(p[0].b, 80);           // gövde bölgesi kırmızı
            Assert.AreEqual(128, p[3].r); Assert.AreEqual(128, p[3].b);      // diğer bölge değişmedi
            Assert.AreSame(_tex, _mat.GetTexture("_BaseMap"), "kaynak malzeme değişmez");
        }
    }
}
