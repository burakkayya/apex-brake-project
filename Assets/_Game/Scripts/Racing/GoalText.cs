using System.Globalization;
using ApexBrake.Game;
using ApexBrake.Localization;

namespace ApexBrake.Racing
{
    /// <summary>Bölüm hedeflerinin ve sürelerin yazıları.</summary>
    public static class GoalText
    {
        static CultureInfo Kultur => LanguageService.Current == LanguageService.Turkish ? Tr : CultureInfo.InvariantCulture;
        static readonly CultureInfo Tr = Virgullu();
        static CultureInfo Virgullu() { var c = (CultureInfo)CultureInfo.InvariantCulture.Clone(); c.NumberFormat.NumberDecimalSeparator = ","; return c; }

        public static string Seconds(float s) => s.ToString("0.0", Kultur);
        public static string Time(LevelGoals g) => LanguageService.Format("goal_time", Seconds(g.TimeSeconds));

        public static string Task(LevelGoals g)
        {
            switch (g.Task)
            {
                case TaskKind.Energy: return LanguageService.Format("goal_energy", g.Amount);
                case TaskKind.NoContact: return LanguageService.Get("goal_contact");
                case TaskKind.Slipstream: return LanguageService.Format("goal_draft", g.Amount);
                case TaskKind.Speed: return LanguageService.Format("goal_speed", g.Amount);
                default: return LanguageService.Get("goal_clean");
            }
        }
    }
}
