using System.Collections.Generic;

namespace ApexBrake.Localization
{
    /// <summary>Arayüz dize tablosu (anahtar → TR, EN). Biçim yer tutucuları string.Format sözdizimiyle.</summary>
    public static class StringTable
    {
        public static readonly IReadOnlyDictionary<string, (string tr, string en)> Entries = new Dictionary<string, (string, string)>
        {
            ["upg_accel"] = ("İvme", "Accel"),
            ["upg_speed"] = ("Hız", "Speed"),
            ["upg_tire"] = ("Lastik", "Tires"),
            ["upg_income"] = ("Gelir", "Income"),
            ["upg_level"] = ("Sv {0}", "Lv {0}"),
            ["upg_max"] = ("MAKS", "MAX"),
            ["main_race"] = ("YARIŞ", "RACE"),
            ["main_level"] = ("Bölüm {0}", "Level {0}"),
            ["main_locked"] = ("Kilitli", "Locked"),
            ["main_best"] = ("En iyi: {0}", "Best: {0}"),
            ["main_world_done"] = ("Şehir tamamlandı!", "City complete!"),
            ["main_garage"] = ("GARAJ", "GARAGE"),
            ["hud_level"] = ("BÖLÜM {0}", "LEVEL {0}"),
            ["hud_start"] = ("BAŞLA", "GO"),
            ["hud_speed"] = ("{0} km/sa", "{0} km/h"),
            ["hud_sliding"] = ("KAYIYORSUN", "SLIDING"),
            ["hud_airborne"] = ("HAVADA", "AIRBORNE"),
            ["hud_contact"] = ("TEMAS", "CONTACT"),
            ["hud_drift"] = ("DRIFT", "DRIFT"),
            ["hud_overtake"] = ("SOLLAMA", "OVERTAKE"),
            ["res_out"] = ("OYUN DIŞI", "OUT"),
            ["res_time"] = ("{0} sn", "{0} s"),
            ["res_reward"] = ("Kazanç", "Earned"),
            ["res_win_needed"] = ("Geçmek için 1. ol", "Finish 1st to advance"),
            ["res_unlocked"] = ("Yeni bölüm açıldı!", "New level unlocked!"),
            ["res_retry"] = ("TEKRAR", "RETRY"),
            ["res_next"] = ("SONRAKİ BÖLÜM", "NEXT LEVEL"),
            ["res_garage"] = ("GARAJ", "GARAGE"),
            ["st_finished"] = ("Bitti", "Finished"),
            ["st_offroad"] = ("Yol dışı", "Off road"),
            ["st_flipped"] = ("Takla", "Flipped"),
            ["st_fell"] = ("Düştü", "Fell"),
            ["st_racing"] = ("Yarışta", "Racing"),
            ["name_you"] = ("Sen", "You"),
            ["bot_master"] = ("Usta", "Ace"),
            ["bot_balanced"] = ("Dengeli", "Steady"),
            ["bot_reckless"] = ("Atak", "Wild"),
            ["bot_slow"] = ("Yavaş", "Slow"),
            ["set_language"] = ("Türkçe", "English"),
            ["car_van"] = ("Panelvan", "Van"),
            ["car_pickup"] = ("Pikap", "Pickup"),
            ["car_hatchback"] = ("Hatchback", "Hatchback"),
            ["car_classic"] = ("Klasik", "Classic"),
            ["car_police"] = ("Polis", "Police"),
            ["car_muscle"] = ("Muscle", "Muscle"),
            ["car_sport"] = ("Spor", "Sports car"),
            ["car_gears"] = ("{0} vites", "{0}-speed"),
        };
    }
}
