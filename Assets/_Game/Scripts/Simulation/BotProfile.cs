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
        public float DriftChance;              // viraj başına bilerek hızlı girip drift atma olasılığı
        public float DriftPush = 0.12f;        // drift atacağı virajda tutunma kanaatine eklenen oran (daha hızlı giriş)
        public float DriftMinRadius;           // bundan dar virajlarda bilerek drift atmaz (m; 0 = her virajda)

        // Kişilikler: Usta en iyisi, Dengeli ve Yavaş daha temkinli, Atak riskli. Oyundaki rekabeti bölüme göre rakip gücü
        // (BalanceTable.RivalLevel) ve geride kalan botlara yetişme desteği sağlar.
        public static BotProfile Master() => new BotProfile { Name = "Usta", Skill = 0.9f, Courage = 1.0f,
            MistakeChance = 0.02f, HeroChance = 0.25f, ReactionTime = 0.06f, Wander = 0.25f, DriftChance = 0.25f, DriftPush = 0.08f, DriftMinRadius = 40f };
        public static BotProfile Balanced() => new BotProfile { Name = "Dengeli", Skill = 0.7f, Courage = 0.95f,
            MistakeChance = 0.06f, HeroChance = 0.10f, ReactionTime = 0.10f, DriftChance = 0.15f, DriftPush = 0.08f, DriftMinRadius = 40f };
        // Atak bilerek riskli kalır: bazı yarışlarda yoldan çıkar, çıkmadığında hızlıdır (BotDriverTests bunu denetler).
        public static BotProfile Reckless() => new BotProfile { Name = "Atak", Skill = 0.45f, Courage = 1.2f,
            MistakeChance = 0.2f, HeroChance = 0.12f, ReactionTime = 0.12f, Wander = 0.45f, DriftChance = 0.5f, DriftPush = 0.16f };
        public static BotProfile Slow() => new BotProfile { Name = "Yavas", Skill = 0.75f, Courage = 0.95f,
            MistakeChance = 0.04f, HeroChance = 0.10f, ReactionTime = 0.11f, EngineFactor = 0.97f, TopSpeedFactor = 0.98f,
            DriftChance = 0.05f, DriftPush = 0.06f, DriftMinRadius = 60f };
    }
}
