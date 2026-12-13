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
            ["hud_draft"] = ("RÜZGAR ARKASI", "SLIPSTREAM"),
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
            ["tut_controls"] = ("Ekrana dokun ve basılı tut = FREN\nBırak = GAZ", "Touch and hold = BRAKE\nRelease = GAS"),
            ["tut_brake"] = ("Viraj geliyor!\nŞimdi FRENE BAS", "Corner ahead!\nBRAKE now"),
            ["tut_release"] = ("Güzel! Virajın ortasında bırak, gaza bas", "Nice! Release mid-corner to accelerate"),
            ["tut_drift"] = ("Hızlı virajda araba drift atar.\nÇok hızlı girersen savrulursun!", "Fast corners make you drift.\nToo fast and you spin out!"),
            ["tut_draft"] = ("Rakibin arkasına gir:\nrüzgar arkası seni hızlandırır", "Get behind a rival:\nthe slipstream speeds you up"),
            ["tut_ramp"] = ("Rampadan önce yavaşla:\nhavada fren tutmaz!", "Slow down before the ramp:\nbrakes don't work in the air!"),
            ["tut_back"] = ("En arkadan başlıyorsun.\nGeç frenle, rakipleri geç!", "You start at the back.\nBrake late, pass them all!"),

            // ana ekran, harita, ayarlar
            ["main_map"] = ("HARİTA", "MAP"),
            ["main_class"] = ("{0}  •  {1} vites", "{0}  •  {1}-speed"),
            ["map_title"] = ("BÖLÜMLER", "LEVELS"),
            ["map_locked"] = ("Kilitli", "Locked"),
            ["map_current"] = ("Sıradaki", "Next up"),
            ["set_title"] = ("AYARLAR", "SETTINGS"),
            ["set_sound"] = ("Ses efektleri", "Sound effects"),
            ["set_music"] = ("Müzik", "Music"),
            ["set_vibration"] = ("Titreşim", "Vibration"),
            ["set_lang_label"] = ("Dil", "Language"),

            // duraklatma
            ["pause_title"] = ("DURAKLATILDI", "PAUSED"),
            ["pause_resume"] = ("DEVAM", "RESUME"),
            ["pause_restart"] = ("YENİDEN BAŞLA", "RESTART"),
            ["pause_garage"] = ("GARAJA DÖN", "GARAGE"),

            // yarış göstergesi
            ["hud_to_finish"] = ("BİTİŞ {0} m", "FINISH {0} m"),
            ["hud_leader"] = ("LİDER", "LEADER"),
            ["hud_gap_ahead"] = ("ÖNDEKİ {0} m", "AHEAD {0} m"),
            ["hud_overtook"] = ("SOLLADIN!", "OVERTAKE!"),
            ["hud_passed"] = ("GEÇİLDİN", "PASSED"),

            // ödül şovu
            ["res_win"] = ("KAZANDIN!", "YOU WIN!"),
            ["res_podium"] = ("İYİ YARIŞ", "GOOD RACE"),
            ["res_lose"] = ("YENİLDİN", "DEFEATED"),
            ["res_gap"] = ("Birinciye {0} sn kaldı", "{0} s behind the winner"),
            ["res_suggest"] = ("Öneri: {0} yükselt", "Tip: upgrade {0}"),
            ["res_suggest_out"] = ("Virajdan önce daha erken yavaşla", "Slow down earlier before corners"),
            ["res_standings"] = ("SIRALAMA", "STANDINGS"),
        };
    }
}
