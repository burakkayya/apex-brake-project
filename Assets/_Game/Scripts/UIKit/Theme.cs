using TMPro;
using UnityEngine;

namespace ApexBrake.UIKit
{
    /// <summary>
    /// Motorsport arayüz teması: grafit/gece mavisi koyu yüzeyler, tek vurgu rengi (Apex sarısı; ana eylem), anlam renkleri yalnız
    /// durum için (fren kırmızı, olumlu yeşil, bilgi camgöbeği). Yazı: Exo 2 (başlık ve sayılar eğik siyah; etiketler düz, aralıklı
    /// büyük harf), ikonlar Material Symbols. Yazı tipi varlıkları Editor'de üretilir (UiAssetBuilder) ve Resources/UI altından yüklenir;
    /// bulunamazsa TMP varsayılanına düşer (testler ve eski sahneler bozulmaz).
    /// </summary>
    public static class Theme
    {
        // ---- zemin ve yüzeyler ----
        public static readonly Color Bg0 = Hex(0x06080D), Bg1 = Hex(0x0C1019), Bg2 = Hex(0x141A26);
        public static readonly Color Surface = Hex(0x121824, 0.94f), Surface2 = Hex(0x1A2131, 0.96f), SurfaceHi = Hex(0x242D40, 0.98f);
        public static readonly Color Glass = Hex(0x0A0E16, 0.72f), GlassHi = Hex(0x101624, 0.82f);
        public static readonly Color Stroke = new Color(1f, 1f, 1f, 0.08f), StrokeHi = new Color(1f, 1f, 1f, 0.18f);

        // ---- metin ----
        public static readonly Color Text = Color.white, Text2 = Hex(0xA9B2C4), Text3 = Hex(0x687287), Ink = Hex(0x15120A);
        public static readonly Color Muted = Text2, Dim = Text3;

        // ---- vurgu ve anlam renkleri ----
        public static readonly Color Accent = Hex(0xFFD21F), AccentHi = Hex(0xFFE265), AccentDeep = Hex(0xF2A900);
        public static readonly Color Yellow = Accent;
        public static readonly Color Red = Hex(0xFF3B3F), RedDeep = Hex(0xC8141E);
        public static readonly Color Green = Hex(0x2BE38C), GreenDeep = Hex(0x0FA868);
        public static readonly Color Cyan = Hex(0x3CCBFF), Blue = Hex(0x3B82FF), Violet = Hex(0x9D8CFF), Orange = Hex(0xFF8A1F);
        public static readonly Color Gold = Hex(0xFFC83A), Silver = Hex(0xC9D2E3), Bronze = Hex(0xDB8C52);
        public static readonly Color Shadow = new Color(0f, 0f, 0f, 0.5f);

        public static Color Hex(int rgb, float a = 1f) =>
            new Color(((rgb >> 16) & 0xFF) / 255f, ((rgb >> 8) & 0xFF) / 255f, (rgb & 0xFF) / 255f, a);

        public static Color WithA(this Color c, float a) { c.a = a; return c; }

        public static Color RankColor(int rank) => rank == 1 ? Gold : rank == 2 ? Silver : rank == 3 ? Bronze : Text2;

        // ---- ölçüler (1080×1920 referans) ----
        public const float Gutter = 40f;          // ekran kenar boşluğu
        public const float Gap = 16f;             // öğe arası
        public const float Radius = 14f;          // kart köşesi (pah)
        public const float ButtonSkew = 0.16f;    // düğme yüksekliğine oranla eğim

        // ---- yazı tipleri ----
        /// <summary>Title: eğik siyah (büyük sayılar, başlıklar). Heavy: eğik ekstra kalın (düğme, kart başlığı).
        /// Bold: düz ekstra kalın (aralıklı büyük harf etiketler). Body: düz yarı kalın (gövde metni).</summary>
        public enum Font { Title, Heavy, Bold, Body, Icons }
        public enum Style { Plain, Shadow, Outline }

        static TMP_FontAsset[] _fonts;
        static Material[,] _mats;

        public const string FontDir = "UI/Fonts/";
        public static readonly string[] FontNames = { "Exo2-BlackItalic SDF", "Exo2-ExtraBoldItalic SDF", "Exo2-ExtraBold SDF", "Exo2-SemiBold SDF", "MaterialSymbolsRounded SDF" };
        public static readonly string[] StyleSuffix = { "", " Shadow", " Outline" };

        public static TMP_FontAsset FontAsset(Font f)
        {
            Load();
            return _fonts[(int)f] != null ? _fonts[(int)f] : TMP_Settings.defaultFontAsset;
        }

        public static Material FontMaterial(Font f, Style s)
        {
            Load();
            var m = _mats[(int)f, (int)s];
            if (m != null) return m;
            var fa = FontAsset(f);
            return fa != null ? fa.material : null;
        }

        static void Load()
        {
            if (_fonts != null) return;
            _fonts = new TMP_FontAsset[FontNames.Length];
            _mats = new Material[FontNames.Length, StyleSuffix.Length];
            for (int i = 0; i < FontNames.Length; i++)
            {
                _fonts[i] = Resources.Load<TMP_FontAsset>(FontDir + FontNames[i]);
                for (int s = 0; s < StyleSuffix.Length; s++)
                    _mats[i, s] = s == 0 ? (_fonts[i] != null ? _fonts[i].material : null) : Resources.Load<Material>(FontDir + FontNames[i] + StyleSuffix[s]);
            }
        }

        public const string TextChars =
            " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~" +
            "ÇçĞğİıÖöŞşÜüÂâÎîÛûÄäËëÏïÉéÈèÀàÁáÍíÓóÚúÑñßÅå₺€£·•…–—°×→←↑↓";
        static bool _warm;

        /// <summary>Açılışta harfleri ve ikonları atlasa önceden yükler (yarış ortasında glif üretimi takılması olmasın).</summary>
        public static void Prewarm()
        {
            if (_warm) return;
            _warm = true;
            Load();
            for (int i = 0; i < _fonts.Length; i++)
            {
                var fa = _fonts[i];
                if (fa == null || fa.atlasPopulationMode != AtlasPopulationMode.Dynamic) continue;
                if (i == (int)Font.Icons) fa.TryAddCharacters(IconChars(), out _);
                else fa.TryAddCharacters(TextChars, out _);
            }
        }

        static string IconChars()
        {
            var sb = new System.Text.StringBuilder();
            foreach (var f in typeof(Theme).GetFields(System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Static))
                if (f.IsLiteral && f.FieldType == typeof(string) && f.Name.StartsWith("Ic")) sb.Append((string)f.GetRawConstantValue());
            return sb.ToString();
        }

        /// <summary>Metne tema yazı tipini ve stilini uygular.</summary>
        public static void Apply(TMP_Text t, Font f, Style s = Style.Plain)
        {
            if (t == null) return;
            var fa = FontAsset(f);
            if (fa != null) t.font = fa;
            var m = FontMaterial(f, s);
            if (m != null) t.fontSharedMaterial = m;
            t.fontStyle = FontStyles.Normal;
        }

        /// <summary>
        /// Etiket biçimi: harf aralığı. Metin büyük harfle verilir (LanguageService.Upper) — TMP'nin büyük harf biçimi cihaz
        /// kültürüne bağlıdır ve Türkçe "i"yi "I" yapabilir.
        /// </summary>
        public static void Caps(TMP_Text t, float spacing = 8f)
        {
            if (t == null) return;
            t.characterSpacing = spacing;
        }

        // ---- ikonlar (Material Symbols Rounded, dolu, 700) ----
        public const string IcHome = "", IcSettings = "", IcPause = "", IcPlay = "", IcLock = "",
            IcLockOpen = "", IcTrophy = "", IcSpeed = "", IcBolt = "", IcTire = "", IcCoin = "",
            IcMusic = "", IcMusicOff = "", IcVolume = "", IcVolumeOff = "", IcVibration = "",
            IcVibrationOff = "", IcLanguage = "", IcFlag = "", IcFinish = "", IcStar = "",
            IcBack = "", IcForward = "", IcChevronLeft = "", IcChevronRight = "", IcReplay = "",
            IcCheck = "", IcClose = "", IcTrendingUp = "", IcRocket = "", IcPremium = "", IcMap = "",
            IcGarage = "", IcPayments = "", IcAdd = "", IcUpgrade = "", IcTimer = "", IcFire = "",
            IcMedal = "", IcTouch = "", IcExit = "", IcSwap = "", IcInfo = "", IcWarning = "",
            IcCelebration = "", IcCar = "", IcRoute = "", IcLeaderboard = "";
    }
}
