using TMPro;
using UnityEngine;

namespace ApexBrake.UIKit
{
    /// <summary>
    /// Canlı arcade teması: koyu lacivert-mor zemin, turuncu/sarı vurgu, kalın eğik Exo 2 yazı ve Material Symbols ikonları.
    /// Yazı tipi varlıkları ve malzeme ön ayarları Editor'de üretilir (UiAssetBuilder) ve Resources/UI altından yüklenir;
    /// bulunamazsa TMP varsayılanına düşer (testler ve eski sahneler bozulmaz).
    /// </summary>
    public static class Theme
    {
        // ---- renkler ----
        public static readonly Color BgTop = Hex(0x2A1A6E), BgMid = Hex(0x18145A), BgBottom = Hex(0x080B26);
        public static readonly Color Panel = Hex(0x141A45, 0.94f), PanelLight = Hex(0x232C6A, 0.96f), PanelEdge = Hex(0x4B58B8);
        public static readonly Color Accent = Hex(0xFF6A13), AccentHot = Hex(0xFFB423), Yellow = Hex(0xFFD43B);
        public static readonly Color Cyan = Hex(0x2EE6FF), Blue = Hex(0x3D7BFF), Purple = Hex(0x9B5CFF);
        public static readonly Color Green = Hex(0x26D07C), GreenDark = Hex(0x0E9A55), Red = Hex(0xFF3B5C), RedDark = Hex(0xC4173A);
        public static readonly Color Text = Color.white, Muted = Hex(0xA5B0E0), Dim = Hex(0x6B76A8), Ink = Hex(0x0A0D24);
        public static readonly Color Gold = Hex(0xFFC93C), Silver = Hex(0xC9D3E8), Bronze = Hex(0xE08A4B);
        public static readonly Color Shadow = new Color(0f, 0f, 0.05f, 0.55f);

        public static Color Hex(int rgb, float a = 1f) =>
            new Color(((rgb >> 16) & 0xFF) / 255f, ((rgb >> 8) & 0xFF) / 255f, (rgb & 0xFF) / 255f, a);

        public static Color WithA(this Color c, float a) { c.a = a; return c; }

        public static Color RankColor(int rank) => rank == 1 ? Gold : rank == 2 ? Silver : rank == 3 ? Bronze : Muted;

        // ---- yazı tipleri ----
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
