using System.Linq;
using NUnit.Framework;
using UnityEngine;
using ApexBrake.Dunya;

namespace ApexBrake.Tests
{
    /// <summary>Her dünyanın yolu kendine özgüdür; asfalt yalnız şehir türü dünyalarda. Arabaların canlı parçaları (kanat, egzoz, sürücü) her modelde vardır.</summary>
    public class WorldRoadTests
    {
        static readonly string[] Boyasiz = { "kar", "col", "orman", "dag", "volkan", "kanyon", "maden", "yeralti", "uzay" };

        [Test]
        public void EveryWorld_HasItsOwnRoadSurface()
        {
            var renkler = new System.Collections.Generic.HashSet<Color>();
            foreach (var w in DunyaPaketi.Anahtarlar)
            {
                var t = Resources.Load<Texture2D>("Yol/" + w); Assert.IsNotNull(t, w + ": yol dokusu yok");
                Assert.AreEqual(TextureWrapMode.Repeat, t.wrapMode, w); Assert.AreEqual(512, t.width, w); Assert.AreEqual(1024, t.height, w); Assert.Greater(t.mipmapCount, 5, w);
                Assert.IsTrue(renkler.Add(DunyaYol.Al(w).R0), w + ": rengi başka bir dünyayla aynı");
            }
        }

        [Test]
        public void OnlyPavedWorlds_HavePaintedLanes()
        {
            foreach (var w in DunyaPaketi.Anahtarlar) Assert.AreEqual(Boyasiz.Contains(w), DunyaYol.Al(w).Ham, w);
        }

        [Test]
        public void EveryCar_HasMovingWing_ExhaustAndDriver()
        {
            for (int d = 1; d <= DunyaPaketi.Anahtarlar.Length; d++)
                using (var p = DunyaPaketi.Yukle(d))
                {
                    Assert.AreEqual(5, p.Arabalar.Count, p.Anahtar);
                    foreach (var a in p.Arabalar)
                    {
                        string ad = p.Anahtar + "/" + a.Anahtar; Assert.Greater(a.Egzoz.Length, 0, ad + ": egzoz yok"); Assert.Greater(a.Kanat.x, .3f, ad + ": kanat yok"); Assert.Less(a.Kanat.y, 0f, ad + ": kanat arkada değil"); Assert.Greater(a.Koltuk.x, .2f, ad + ": sürücü yok");
                    }
                }
        }
    }
}
