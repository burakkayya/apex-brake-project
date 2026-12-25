using ApexBrake.Game;

namespace ApexBrake.Racing
{
    /// <summary>Arayüz yazar, yarış sahnesi okur: dünya, bölüm, oyuncunun fizik çarpanları ve yarış kimliği (ödülün tek kez işlenmesi için).</summary>
    public static class RaceSetup
    {
        public static bool HasValue { get; private set; }
        public static int World { get; private set; } = 1;
        public static int Level { get; private set; } = 1;
        public static PhysicsFactors Player { get; private set; } = PhysicsFactors.One;
        public static long RaceToken { get; private set; }

        public static void Set(int level, PhysicsFactors player, long raceToken, int world = 1)
        {
            World = world; Level = level; Player = player; RaceToken = raceToken; HasValue = true;
        }

        public static void Clear()
        {
            HasValue = false; World = 1; Level = 1; Player = PhysicsFactors.One; RaceToken = 0;
        }
    }
}
