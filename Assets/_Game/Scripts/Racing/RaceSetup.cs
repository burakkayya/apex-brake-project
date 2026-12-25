using ApexBrake.Game;

namespace ApexBrake.Racing
{
    /// <summary>Arayüz yazar, yarış sahnesi okur: dünya, bölüm, oyuncunun yükseltme çarpanları, arabası, yarış kimliği (ödülün tek kez işlenmesi için)
    /// ve günün pisti olup olmadığı (o zaman rakipler de aynı güçtedir).</summary>
    public static class RaceSetup
    {
        public static bool HasValue { get; private set; }
        public static int World { get; private set; } = 1;
        public static int Level { get; private set; } = 1;
        public static PhysicsFactors Player { get; private set; } = PhysicsFactors.One;
        public static long RaceToken { get; private set; }
        /// <summary>Oyuncunun arabası (Cars kimliği); −1 = dünyanın ilk arabası.</summary>
        public static int Car { get; private set; } = -1;
        public static bool Daily { get; private set; }

        public static void Set(int level, PhysicsFactors player, long raceToken, int world = 1, int car = -1, bool daily = false)
        {
            World = world; Level = level; Player = player; RaceToken = raceToken; Car = car; Daily = daily; HasValue = true;
        }

        public static void Clear()
        {
            HasValue = false; World = 1; Level = 1; Player = PhysicsFactors.One; RaceToken = 0; Car = -1; Daily = false;
        }
    }
}
