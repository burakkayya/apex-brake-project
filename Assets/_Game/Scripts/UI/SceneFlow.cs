using UnityEngine.SceneManagement;
using ApexBrake.Game;
using ApexBrake.Racing;

namespace ApexBrake.UI
{
    /// <summary>Sahne akışı: Boot → Main ↔ Race. Yarış başlatma: yeni kimlik, RaceSetup, Race sahnesi. Tekrar denemede sahne yeniden yüklenmez.</summary>
    public static class SceneFlow
    {
        public const string Boot = "Boot", Main = "Main", Race = "Race";

        public static bool InBuild(string scene) => SceneUtility.GetBuildIndexByScenePath("Assets/_Game/Scenes/" + scene + ".unity") >= 0;

        public static void StartRace(GameSession s, int level, int world = 0)
        {
            if (world > 0) s.SelectedWorld = world;
            s.SelectedLevel = level;
            Kur(s, level);
            SceneManager.LoadScene(Race);
        }

        static void Kur(GameSession s, int level) => RaceSetup.Set(level, s.PlayerFactors, s.BeginRace(), s.SelectedWorld, s.SelectedCar);

        /// <summary>Günün pisti: bir hak harcar; hak yoksa false.</summary>
        public static bool StartDaily(GameSession s)
        {
            if (!GunuKur(s)) return false;
            SceneManager.LoadScene(Race); return true;
        }

        static bool GunuKur(GameSession s)
        {
            var g = s.DailyTrack; long token = s.BeginDaily(); if (token == 0) return false;
            RaceSetup.Set(g.Level, Daily.Factors(s.Balance), token, g.World, g.Car, true); return true;
        }

        /// <summary>Oynanan pist hemen yeniden: arabalar çizgiye döner, sahne yüklenmez. Günün pistinde hak kalmadıysa false.</summary>
        public static bool Again(GameSession s, RaceSession oturum)
        {
            if (s == null || oturum.RaceToken <= 0) { oturum.Load(oturum.Level); return true; }
            if (oturum.DailyTrack is DailyTrack eski)
            {
                bool ayni = eski.Key == s.DailyTrack.Key; if (!GunuKur(s)) return false;
                if (!ayni) { SceneManager.LoadScene(Race); return true; }   // gece yarısı geçti: bugünün pisti başka
            }
            else { s.SelectedWorld = oturum.world; s.SelectedLevel = oturum.Level; Kur(s, oturum.Level); }
            oturum.Again(); return true;
        }

        public static void ToMain()
        {
            RaceSetup.Clear();
            SceneManager.LoadScene(Main);
        }
    }
}
