using UnityEngine.SceneManagement;
using ApexBrake.Racing;

namespace ApexBrake.UI
{
    /// <summary>Sahne akışı: Boot → Main ↔ Race. Yarış başlatma: yeni kimlik, RaceSetup, Race sahnesi.</summary>
    public static class SceneFlow
    {
        public const string Boot = "Boot", Main = "Main", Race = "Race";

        public static bool InBuild(string scene) => SceneUtility.GetBuildIndexByScenePath("Assets/_Game/Scenes/" + scene + ".unity") >= 0;

        public static void StartRace(GameSession s, int level, int world = 0)
        {
            if (world > 0) s.SelectedWorld = world;
            s.SelectedLevel = level;
            long token = s.BeginRace();
            RaceSetup.Set(level, s.PlayerFactors, token, s.SelectedWorld);
            SceneManager.LoadScene(Race);
        }

        public static void ToMain()
        {
            RaceSetup.Clear();
            SceneManager.LoadScene(Main);
        }
    }
}
