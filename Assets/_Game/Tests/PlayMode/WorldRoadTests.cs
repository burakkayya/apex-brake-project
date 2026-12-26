using System.Linq;
using NUnit.Framework;
using UnityEngine;
using ApexBrake.Dunya;
using ApexBrake.Game;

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

        /// <summary>Çevre her bölümde o bölümün pistine göre yerleşir. Parça dizisi değişip çevre yeniden aktarılmazsa binalar yolun üstünde kalır (AgentScripts/yol_bos_mu.py ayrıntısını gösterir).</summary>
        [Test]
        public void EveryLevel_SceneryIsLaidOutForItsOwnTrack()
        {
            for (int d = 1; d <= DunyaPaketi.Anahtarlar.Length; d++)
                using (var p = DunyaPaketi.Yukle(d))
                    for (int b = 1; b <= 10; b++) Assert.AreEqual(LevelCatalog.Get(d, b).LengthMeters, p.Bolum(b).Uzunluk, 2f, $"{p.Anahtar} {b}: çevre başka bir piste göre yerleşik");
        }

        /// <summary>Daralan yolda gevşek kenar incelir: bariyer ve direklerin durduğu çizgiye taşmaz.</summary>
        [Test]
        public void LooseEdge_TapersWithTheRoad()
        {
            foreach (int serit in new[] { 5, 3, 2 }) { float h = ApexBrake.Track.TrackPieceGeometry.HalfWidth(serit); Assert.AreEqual(serit * 1.6f + 1.5f, h + ApexBrake.Track.TrackPieceGeometry.Shoulder(h), .01f, serit + " şerit"); }
        }

        [Test]
        public void OnlyPavedWorlds_HavePaintedLanes()
        {
            foreach (var w in DunyaPaketi.Anahtarlar) Assert.AreEqual(Boyasiz.Contains(w), DunyaYol.Al(w).Ham, w);
        }

        [Test]
        public void EveryCar_HasMovingWing_ExhaustAndDriver()
        {
            int solda = 0;
            for (int d = 1; d <= DunyaPaketi.Anahtarlar.Length; d++)
                using (var p = DunyaPaketi.Yukle(d))
                {
                    Assert.AreEqual(5, p.Arabalar.Count, p.Anahtar);
                    foreach (var a in p.Arabalar)
                    {
                        string ad = p.Anahtar + "/" + a.Anahtar; Assert.Greater(a.Egzoz.Length, 0, ad + ": egzoz yok"); Assert.Greater(a.Kanat.x, .3f, ad + ": kanat yok"); Assert.Less(a.Kanat.y, 0f, ad + ": kanat arkada değil"); Assert.Greater(a.Koltuk.x, .2f, ad + ": sürücü yok"); Assert.LessOrEqual(a.Koltuk.z, 0f, ad + ": sürücü solda ya da ortada oturur"); if (a.Koltuk.z < -.1f) solda++;
                    }
                }
            Assert.Greater(solda, 60, "çoğu araba soldan direksiyonlu");
        }
    }
}
