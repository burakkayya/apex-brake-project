using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Dunya
{
    /// <summary>
    /// Her dünyanın yol yüzeyi. Asfalt yalnız şehir, pist, otoyol, metropol ve neonda; ötekilerin kendi zemini var. Tutunma dünyaya göre Goals.WorldPhysics'ten gelir; yolun kenarındaki gevşek şerit fizikte de kaygandır (TrackLayers.ShoulderFriction).
    /// Doku ArtSource/tools/yol/yol.py, gölgelendirici Resources/Golge/DunyaYol.shader.
    /// </summary>
    public sealed class DunyaYol
    {
        /// <summary>Boyasız yol: şerit çizgisi ve bordür yerine kenarda yığın ve işaret kazığı, fren yerinde ezilmiş oluklar.</summary>
        public bool Ham;
        /// <summary>Rıhtım: boyunca gömülü vinç rayları.</summary>
        public bool Ray;
        /// <summary>Zemin tonunun ne kadarı bölümün kendi toprağından gelir.</summary>
        public float Uyum;
        public Color R0, R1, Yama, Cizgi, Iz, Ort, Kazik, KazikTepe;
        public float YamaP, CizgiI, IzP, Ortme = 1f, Kesik, Cift, IzEn = .27f, OrtG, Tane = .16f, Parlak, IsiKenar, Leke = .22f, Yigin;
        /// <summary>Yakında yüzeyin kabartısı. Oluklu betonda az: enine çizgiler göz yormasın.</summary>
        public float Kabarti = 1f;
        /// <summary>Arabaya bulaşan: 0 toz/çamur, 1 kar, 2 su; renk yolun kendisinden.</summary>
        public int Kir; public Color KirRenk;

        static Color H(int h) => new Color(((h >> 16) & 255) / 255f, ((h >> 8) & 255) / 255f, (h & 255) / 255f);

        static readonly Dictionary<string, DunyaYol> T = new Dictionary<string, DunyaYol>
        {
            ["sehir"] = new DunyaYol { R0 = H(0x37353d), R1 = H(0x434149), Yama = H(0x2b2a31), Cizgi = H(0x211f25), Iz = H(0x29272e), Ortme = .75f, Kesik = .35f, Cift = .5f, KirRenk = H(0x4a443c) },
            ["pist"] = new DunyaYol { R0 = H(0x3a3c42), R1 = H(0x45474e), Yama = H(0x33353b), Cizgi = H(0x2a2b30), Iz = H(0x232428), Ortme = .9f, Kesik = .15f, IzEn = .36f, KirRenk = H(0x3a3733) },
            ["kar"] = new DunyaYol { Ham = true, R0 = H(0xdfeaf4), R1 = H(0xc3d5e6), Yama = H(0x8fc0dc), YamaP = .75f, Cizgi = H(0xf4f9fd), Iz = H(0x59687a), IzP = .35f, Kesik = .8f, Cift = 1f, Ort = H(0xf2f7fc), OrtG = 2.0f, Yigin = .34f, Tane = .07f, Leke = .12f, Kazik = H(0xe8501e), KazikTepe = H(0xf4f6f8), Kir = 1, KirRenk = H(0xd9e4ef) },
            ["col"] = new DunyaYol { Ham = true, Uyum = .45f, R0 = H(0xcf9a58), R1 = H(0xb98145), Yama = H(0xe3bb7e), Cizgi = H(0xa9743c), Iz = H(0x80552c), Kesik = .7f, Cift = 1f, Ort = H(0xe6c189), OrtG = 2.6f, Yigin = .24f, Kazik = H(0x7a5230), KazikTepe = H(0xe8622a), KirRenk = H(0xc79a62) },
            ["orman"] = new DunyaYol { Ham = true, Uyum = .10f, R0 = H(0x6a4528), R1 = H(0x4f321c), Yama = H(0x2c2620), YamaP = 1f, Cizgi = H(0x7a5636), Iz = H(0x341f10), IzP = .45f, Kesik = .55f, Cift = 1f, Ort = H(0x4f6b2f), OrtG = 1.7f, Yigin = .20f, Kazik = H(0x6b4a2c), KazikTepe = H(0xf0ead8), KirRenk = H(0x4a2f1a) },
            ["sahil"] = new DunyaYol { R0 = H(0xc4b494), R1 = H(0xad9c7e), Yama = H(0xe6cf9c), Cizgi = H(0x8d7d62), Iz = H(0x8f8069), Ortme = .7f, Kesik = .6f, Cift = .6f, Ort = H(0xe8d4a8), OrtG = 1.5f, KirRenk = H(0xd8c29a) },
            ["liman"] = new DunyaYol { Ray = true, R0 = H(0x868d94), R1 = H(0x747c84), Yama = H(0x545c65), YamaP = .6f, Cizgi = H(0x474e56), Iz = H(0x4c5157), Ortme = .8f, Kesik = .5f, Cift = .7f, KirRenk = H(0x6a6258) },
            ["dag"] = new DunyaYol { Ham = true, Uyum = .12f, R0 = H(0x857e74), R1 = H(0x635d55), Yama = H(0x978d7c), Cizgi = H(0x57504a), Iz = H(0x4f4840), Kesik = .45f, Cift = .8f, Ort = H(0x8f8a7c), OrtG = 1.3f, Yigin = .18f, Kazik = H(0xd8322a), KazikTepe = H(0xf2f3ee), KirRenk = H(0x9c9484) },
            ["volkan"] = new DunyaYol { Ham = true, R0 = H(0x3d3537), R1 = H(0x2a2426), Yama = H(0x5a504f), Cizgi = H(0xff5a16), CizgiI = 3.2f, IsiKenar = 4.8f, Iz = H(0x1b1718), Kesik = .3f, Cift = .4f, Ort = H(0x231d1f), OrtG = 1.3f, Yigin = .24f, Kazik = H(0x2b2628), KazikTepe = H(0xff8a2a), KirRenk = H(0x4c4442) },
            ["otoyol"] = new DunyaYol { Kabarti = .2f, R0 = H(0x54565c), R1 = H(0x606268), Yama = H(0x4a4c52), Cizgi = H(0x34363b), Iz = H(0x3a3c41), Ortme = .85f, Kesik = .1f, Cift = .5f, IzEn = .34f, KirRenk = H(0x57524a) },
            ["kanyon"] = new DunyaYol { Ham = true, Uyum = .15f, R0 = H(0xb85a30), R1 = H(0x984523), Yama = H(0xd08250), Cizgi = H(0x6e2e18), Iz = H(0x7c361c), Kesik = .6f, Cift = .9f, Ort = H(0xcc7646), OrtG = 2.1f, Yigin = .26f, Kazik = H(0x5c3420), KazikTepe = H(0xf0dcb8), KirRenk = H(0xb0603a) },
            ["sanayi"] = new DunyaYol { R0 = H(0x74726e), R1 = H(0x625f5c), Yama = H(0x8b929a), YamaP = .8f, Cizgi = H(0x3a3836), Iz = H(0x3b3937), IzP = .15f, Ortme = .85f, Kesik = .45f, Cift = .6f, KirRenk = H(0x3e3a36) },
            ["metropol"] = new DunyaYol { R0 = H(0x2e3440), R1 = H(0x39404d), Yama = H(0x222834), YamaP = 1f, Parlak = .55f, Cizgi = H(0x1c212b), Iz = H(0x232934), Ortme = .7f, Kesik = .3f, Cift = .4f, Kir = 2, KirRenk = H(0x3a4048) },
            ["maden"] = new DunyaYol { Ham = true, Uyum = .10f, R0 = H(0x75645a), R1 = H(0x52453d), Yama = H(0x9a6238), Cizgi = H(0x332a25), Iz = H(0x3a2f29), Kesik = .5f, Cift = 1f, Ort = H(0x6a584c), OrtG = 1.5f, Yigin = .28f, Kazik = H(0xf2b91e), KazikTepe = H(0x1b1b1e), KirRenk = H(0x7a6350) },
            ["yeralti"] = new DunyaYol { Ham = true, R0 = H(0x5c5870), R1 = H(0x454258), Yama = H(0x24283c), YamaP = 1f, Parlak = .16f, Cizgi = H(0x23212f), Iz = H(0x35324a), IzP = .3f, Ortme = .7f, Kesik = .5f, Cift = .5f, Ort = H(0x3b384c), OrtG = 1.2f, Yigin = .22f, Kazik = H(0x3a3648), KazikTepe = H(0x6fe0ff), KirRenk = H(0x5a566a) },
            ["neon"] = new DunyaYol { R0 = H(0x1a1a28), R1 = H(0x242436), Yama = H(0x2c2450), YamaP = .9f, Parlak = .35f, Cizgi = H(0x5a2ec8), CizgiI = .55f, Iz = H(0x101019), Ortme = .8f, Kesik = .15f, Cift = .3f, Kir = 2, KirRenk = H(0x2a2a38) },
            ["uzay"] = new DunyaYol { Ham = true, Uyum = .12f, R0 = H(0x8f8a96), R1 = H(0x6f6a78), Yama = H(0x5f5964), Cizgi = H(0xc4bdc6), Iz = H(0x5d5762), Kesik = .35f, Cift = 1f, Ort = H(0xa8909c), OrtG = 1.8f, Yigin = .24f, Tane = .10f, Kazik = H(0xd9a441), KazikTepe = H(0x58d8ff), KirRenk = H(0x9a939c) },
        };

        public static DunyaYol Al(string dunya) => dunya != null && T.TryGetValue(dunya, out var y) ? y : T["sehir"];

        Color Uy(Color c, Color zemin) { var u = Color.Lerp(c.linear, zemin, Uyum); u.a = 1f; return u; }
        /// <summary>Kenar yığınının rengi (doğrusal): çevrenin toprağına bağlanır.</summary>
        public Color Yan(DunyaBolum b) => Color.Lerp(Ort.linear, Color.Lerp(b.Zemin1, b.Zemin2, .35f), Ham ? .35f : 0f);

        /// <summary>Yolun uzaktan görünen rengi (doğrusal): harita resminde.</summary>
        public Color Orta(DunyaBolum b) { var z = Color.Lerp(b.Zemin1, b.Zemin2, .3f); return Color.Lerp(Uy(R0, z), Uy(R1, z), .5f); }

        static Vector4 V(Color c, float a) => new Vector4(c.r, c.g, c.b, a);

        public void Ayarla(Material m, DunyaBolum b, string dunya)
        {
            var z = Color.Lerp(b.Zemin1, b.Zemin2, .3f); m.SetTexture("_Yuzey", Resources.Load<Texture2D>("Yol/" + dunya));
            m.SetVector("_R0", V(Uy(R0, z), Kabarti)); m.SetVector("_R1", V(Uy(R1, z), 1f)); m.SetVector("_Yama", V(Uy(Yama, z), YamaP)); m.SetVector("_Cizgi", V(Cizgi.linear, CizgiI)); m.SetVector("_Iz", V(Uy(Iz, z), IzP));
            m.SetVector("_IzAyar", new Vector4(Ortme, Kesik, Cift, IzEn)); m.SetVector("_Ort", V(Yan(b), OrtG)); m.SetVector("_Ek", new Vector4(Tane, Mathf.Max(Parlak, b.Islak ? .5f : 0f), IsiKenar, Leke));
        }
    }
}
