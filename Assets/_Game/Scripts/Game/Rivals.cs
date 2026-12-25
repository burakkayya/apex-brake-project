namespace ApexBrake.Game
{
    /// <summary>Rakip sürücü: adı ve kapı numarası. Sürüşü BotProfile'dan gelir.</summary>
    public readonly struct Rival
    {
        public readonly string Name; public readonly int Number;
        public Rival(string name, int number) { Name = name; Number = number; }
    }

    /// <summary>Her dünyanın dört sürücüsü; ilki patrondur (10. bölümde teke tek).</summary>
    public static class Rivals
    {
        public const int PerWorld = 4;
        static readonly string[] Adlar =
        {
            "Kaya 7", "Mira 21", "Tuna 34", "Bora 12",        // şehir
            "Vega 1", "Aras 44", "Lena 18", "Emre 63",        // pist
            "Buz 9", "Asya 27", "Nils 51", "Kar 80",          // kar
            "Akrep 13", "Sina 38", "Yağız 72", "Dora 25",     // çöl
            "Kurt 5", "Defne 31", "Oğuz 88", "İlay 16",       // orman
            "Mercan 11", "Rüzgar 45", "Selin 29", "Koray 67", // sahil
            "Çapa 3", "Naz 52", "Baran 74", "Iris 20",        // liman
            "Doruk 8", "Elif 36", "Şahin 59", "Nova 14",      // dağ
            "Kor 66", "Alaz 23", "Lara 41", "Demir 95",       // volkan
            "Bora 99", "Deniz 17", "Atlas 55", "Maya 33",     // otoyol
            "Çakal 6", "Ezgi 48", "Toprak 71", "Rana 26",     // kanyon
            "Örs 40", "Pars 19", "Ceren 57", "Volt 82",       // sanayi
            "Şimşek 2", "Yaren 35", "Kerem 64", "Luna 28",    // yağmurlu metropol
            "Elmas 10", "Mert 49", "Gaye 77", "Taş 30",       // maden
            "Fener 4", "Su 22", "Kuzey 58", "Alya 91",        // yer altı suları
            "Gece 0", "Neva 37", "Rex 69", "Işıl 15",         // neon
            "Orion 24", "Lyra 42", "Ay 53", "Kaan 86",        // uzay
        };

        /// <summary>Dünyanın i'inci sürücüsü (0 = patron).</summary>
        public static Rival Get(int world, int i)
        {
            int k = (System.Math.Max(1, world) - 1) * PerWorld + i; var s = Adlar[k < 0 ? 0 : k % Adlar.Length]; int b = s.LastIndexOf(' ');
            return new Rival(s.Substring(0, b), int.Parse(s.Substring(b + 1), System.Globalization.CultureInfo.InvariantCulture));
        }

        /// <summary>Rakibin arabası (dünyanın beş arabasından): patron kendi arabasını sürer.</summary>
        public static int Slot(int i) => i == 0 ? Cars.BossSlot : i - 1;
    }
}
