using ApexBrake.Simulation;

namespace ApexBrake.Racing
{
    /// <summary>Denge ölçümünde oyuncu aracını süren otomatik sürücü profilleri (gerçek oyuncunun fren hissinin yaklaşık modeli).</summary>
    public static class PlayerModel
    {
        public static BotProfile Typical() => new BotProfile { Name = "Oyuncu", Skill = 0.6f, Courage = 0.95f,
            MistakeChance = 0.10f, HeroChance = 0.05f, ReactionTime = 0.15f, Wander = 0f, DriftChance = 0.10f, DriftPush = 0.08f, DriftMinRadius = 40f };
        public static BotProfile Good() => new BotProfile { Name = "IyiOyuncu", Skill = 0.8f, Courage = 1.0f,
            MistakeChance = 0.05f, HeroChance = 0.10f, ReactionTime = 0.10f, Wander = 0f, DriftChance = 0.20f, DriftPush = 0.08f, DriftMinRadius = 40f };
    }
}
