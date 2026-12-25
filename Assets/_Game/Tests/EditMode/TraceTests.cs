using NUnit.Framework;
using UnityEngine;
using ApexBrake.Racing;

namespace ApexBrake.Tests.EditMode
{
    /// <summary>İz kaydı: yazıp okuma, süreye göre yer, bozuk metin.</summary>
    public sealed class TraceTests
    {
        static IzKaydi Ornek()
        {
            var iz = new IzKaydi(); iz.Basla();
            for (int i = 0; i <= 500; i++) { float t = i * .02f; iz.Ekle(20f * t, Mathf.Sin(t) * 2f, t); }   // 20 m/s, 10 sn
            return iz;
        }

        [Test]
        public void Position_FollowsRecordedPace()
        {
            var iz = Ornek();
            Assert.IsTrue(iz.Yer(5f, out float d, out float yan));
            Assert.AreEqual(100f, d, 1f); Assert.AreEqual(Mathf.Sin(5f) * 2f, yan, .25f); Assert.AreEqual(yan, iz.YanAt(d), .05f);
            Assert.IsFalse(iz.Yer(60f, out _, out _), "iz bitince ışık yok");
            Assert.IsFalse(iz.Yer(-1f, out _, out _));
        }

        [Test]
        public void Text_RoundTrips_AndRejectsGarbage()
        {
            var iz = Ornek(); typeof(IzKaydi).GetProperty("BitisSuresi").SetValue(iz, 10f);
            var b = IzKaydi.Coz(iz.Yaz());
            Assert.IsNotNull(b); Assert.AreEqual(iz.Sayi, b.Sayi); Assert.AreEqual(10f, b.BitisSuresi, .001f);
            iz.Yer(7f, out float d1, out float y1); b.Yer(7f, out float d2, out float y2);
            Assert.AreEqual(d1, d2, .1f); Assert.AreEqual(y1, y2, .02f);
            foreach (var s in new[] { null, "", "1;0;1,2;3,4", "2;5000;1,2;3,4", "1;5000;1,2;3", "1;5000;1,x;3,4", "1;5000;1,2;3,-4", "1;5000;1,99999;3,4" }) Assert.IsNull(IzKaydi.Coz(s), s);
        }
    }
}
