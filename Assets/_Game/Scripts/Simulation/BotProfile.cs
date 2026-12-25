namespace ApexBrake.Simulation
{
    /// <summary>
    /// Bot sürücünün kişiliği (Racing.BotDriver kullanır). Bunlar oyun kuralı değil, sürücü muhakemesinin değişkenleridir;
    /// sonucu (kayma, yoldan çıkma) fizik verir. Aracın gücü EngineFactor/TopSpeedFactor/TireFactor ile (VehicleUpgrades).
    /// </summary>
    [System.Serializable]
    public sealed class BotProfile
    {
        public string Name;
        public float Skill = 0.7f;             // 0..1; tahmin doğruluğu (viraj tutunması / fren mesafesi kanaatindeki saçılma)
        public float Courage = 1f;             // aracın tutunmasını ne kadar zorladığı (kanaat çarpanı)
        public float MistakeChance;            // engel başına büyük hata olasılığı (tutunmayı abartır ya da fren noktasını kaçırır)
        public float HeroChance;               // engel başına kusursuz geçiş olasılığı
        public float ReactionTime = 0.10f;     // sn; karar bu kadar eski durumla verilir
        public float Wander = 0.35f;           // m; çizgide gezinme genliği
        public float EngineFactor = 1f;        // VehicleUpgrades.Engine
        public float TopSpeedFactor = 1f;      // VehicleUpgrades.TopSpeed
        public float TireFactor = 1f;          // VehicleUpgrades.Tire
        public float Aggression = 0.5f;        // 0..1: sollamada hız farkı ve boşluk toleransı (yüksek = daha atak)
        public bool Defends;                   // arkadan gelen araca düzlükte çizgisini kapatır

        // Kişilikler: Usta en iyisi, Dengeli ve Yavaş daha temkinli, Atak riskli (viraja hızlı girer → daha büyük drift görünümü).
        // Oyundaki rekabeti bölüme göre rakip gücü (BalanceTable.RivalLevel) ve geride kalan botlara yetişme desteği sağlar.
        public static BotProfile Master() => new BotProfile { Name = "Usta", Skill = 0.9f, Courage = 1.0f,
            MistakeChance = 0.02f, HeroChance = 0.25f, ReactionTime = 0.06f, Wander = 0.25f, Aggression = 0.65f, Defends = true };
        public static BotProfile Balanced() => new BotProfile { Name = "Dengeli", Skill = 0.7f, Courage = 0.95f,
            MistakeChance = 0.03f, HeroChance = 0.10f, ReactionTime = 0.10f, Aggression = 0.45f, Defends = true };
        // Atak bilerek riskli kalır: bazı yarışlarda yoldan çıkar, çıkmadığında hızlıdır (BotDriverTests bunu denetler).
        public static BotProfile Reckless() => new BotProfile { Name = "Atak", Skill = 0.45f, Courage = 1.12f,
            MistakeChance = 0.08f, HeroChance = 0.12f, ReactionTime = 0.12f, Wander = 0.45f, Aggression = 0.9f, Defends = true };
        public static BotProfile Slow() => new BotProfile { Name = "Yavas", Skill = 0.75f, Courage = 0.95f,
            MistakeChance = 0.02f, HeroChance = 0.10f, ReactionTime = 0.11f, EngineFactor = 0.97f, TopSpeedFactor = 0.98f, Aggression = 0.25f };
    }
}
