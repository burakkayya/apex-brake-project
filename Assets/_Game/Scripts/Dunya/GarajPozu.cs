using System.Collections.Generic;
using System.Globalization;
using UnityEngine;

namespace ApexBrake.Dunya
{
    /// <summary>Garaj manzarasının kamerası: resmi çeken araç ve ana ekran aynı pozu kullanır. Araba kökte, yola paralel durur.</summary>
    public static class GarajPozu
    {
        /// <summary>Resmin dikey görüş açısı ve en/boy oranı; dar ekranda yanlar, geniş ekranda üst ve alt kesilir.</summary>
        public const float Aci = 50f, Oran = .75f;
        public static readonly Vector3 Yer = new Vector3(4.3f, 2.05f, 8.6f), Bakis = new Vector3(-.15f, 1.15f, 0f);

        public struct Kayit { public int Bolum; public float Yon; }
        static Dictionary<string, Kayit> _k;

        /// <summary>UI/Dunya/garaj.txt: her satırda anahtar, bölüm, yolun yönü.</summary>
        public static Kayit Oku(string anahtar)
        {
            if (_k == null)
            {
                _k = new Dictionary<string, Kayit>(); var t = Resources.Load<TextAsset>("UI/Dunya/garaj");
                if (t != null) foreach (var s in t.text.Split('\n')) { var p = s.Trim().Split(' '); if (p.Length >= 3) _k[p[0]] = new Kayit { Bolum = int.Parse(p[1]), Yon = float.Parse(p[2], CultureInfo.InvariantCulture) }; }
            }
            return _k.TryGetValue(anahtar, out var k) ? k : new Kayit { Bolum = 1 };
        }

        public static void Kamera(Camera c, Vector3 araba, Quaternion yon)
        {
            if (c == null) return; var y = araba + yon * Yer; var b = araba + yon * Bakis;
            c.transform.SetPositionAndRotation(y, Quaternion.LookRotation(b - y)); c.fieldOfView = c.aspect <= Oran ? Aci : 2f * Mathf.Rad2Deg * Mathf.Atan(Mathf.Tan(Aci * .5f * Mathf.Deg2Rad) * Oran / c.aspect); c.nearClipPlane = .3f;
            // kısa ekranda (16:9 ve tablet) manzara alttan sabit kalıp biraz büyür: araba yükselir, adı ve kartlar önünü kapatmaz
            float b2 = Buyume(c.aspect); c.ResetProjectionMatrix(); if (b2 <= 1.001f) return;
            var m = c.projectionMatrix; m.SetRow(0, m.GetRow(0) * b2); m.SetRow(1, m.GetRow(1) * b2 + m.GetRow(3) * (b2 - 1f)); c.projectionMatrix = m;
        }

        /// <summary>Manzaranın ekran oranına göre büyütmesi (1 = uzun telefon).</summary>
        public static float Buyume(float oran) => Mathf.Lerp(1f, 1.16f, Mathf.InverseLerp(.48f, .5625f, oran));
    }
}
