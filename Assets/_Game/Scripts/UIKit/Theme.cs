using TMPro;
using UnityEngine;

namespace ApexBrake.UIKit
{
    /// <summary>
    /// Yazı tipleri ve yarış göstergesinin renkleri; menü ve pencere parçaları (kalıp düğmeler, taşlar, satırlar) Stil ve UiKalip'tedir.
    /// Yazı: Exo 2 (başlık ve sayılar eğik siyah). Yazı tipi varlıkları Editor'de üretilir (UiAssetBuilder), Resources/UI altından yüklenir;
    /// bulunamazsa TMP varsayılanına düşer (testler ve eski sahneler bozulmaz).
    /// </summary>
    public static class Theme
    {
        public static readonly Color Accent = Hex(0xFFC928), Red = Hex(0xF2453D), Green = Hex(0x3CCB5A), Gold = Hex(0xFFC928);

        public static Color Hex(int rgb, float a = 1f) =>
            new Color(((rgb >> 16) & 0xFF) / 255f, ((rgb >> 8) & 0xFF) / 255f, (rgb & 0xFF) / 255f, a);

        public static Color WithA(this Color c, float a) { c.a = a; return c; }

        public const float Gutter = 40f;          // ekran kenar boşluğu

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

        /// <summary>Dokunma simgesi (Material Symbols Rounded).</summary>
        public const string IcTouch = "";
    }
}
