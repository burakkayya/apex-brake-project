using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;

namespace ApexBrake.Localization
{
    /// <summary>
    /// Dil servisi (TR/EN). Kayıtlı dil boşsa cihaz dili Türkçe ise Türkçe, değilse İngilizce; kayıtlı dil her zaman kazanır.
    /// Dize tablosu kodda (<see cref="StringTable"/>); paket/Addressables gerektirmez. Dil değişince <see cref="Changed"/>.
    /// Başlangıç dili Türkçedir (Apply çağrılana kadar).
    /// </summary>
    public static class LanguageService
    {
        public const string Turkish = "tr", English = "en";
        static readonly HashSet<string> Warned = new HashSet<string>();

        public static bool IsReady => true;
        public static IEnumerator Initialize() { yield break; }

        public static string Current { get; private set; } = Turkish;

        /// <summary>Cihaz dili kodu ("tr", "en", ...); testte değiştirilebilir.</summary>
        public static Func<string> DeviceLanguage = () => Application.systemLanguage == SystemLanguage.Turkish ? Turkish
            : Application.systemLanguage == SystemLanguage.English ? English : Application.systemLanguage.ToString().ToLowerInvariant();

        public static event Action Changed;

        public static void Apply(string saved)
        {
            if (saved == Turkish || saved == English) Set(saved);
            else Set(DeviceLanguage() == Turkish ? Turkish : English);
        }

        public static void Set(string code)
        {
            code = code == Turkish ? Turkish : English;
            if (code == Current) return;
            Current = code;
            Changed?.Invoke();
        }

        public static IEnumerable<string> Keys => StringTable.Entries.Keys;

        public static string Get(string key)
        {
            if (key != null && StringTable.Entries.TryGetValue(key, out var e)) return Current == Turkish ? e.tr : e.en;
            if (Warned.Add(key ?? "")) Debug.LogWarning($"[Localization] eksik anahtar: {key}");
            return "#" + key;
        }

        public static string Get(string key, string language)
        {
            if (key != null && StringTable.Entries.TryGetValue(key, out var e)) return language == Turkish ? e.tr : e.en;
            return "#" + key;
        }

        public static string Format(string key, params object[] args) => string.Format(CultureInfo.InvariantCulture, Get(key), args);

        /// <summary>
        /// Dile uygun büyük harf (Türkçede i → İ, ı → I). Arayüz etiketleri için; TMP'nin büyük harf biçimi cihaz kültürüne
        /// bağlı olduğundan Türkçe "i"yi her cihazda doğru büyütmez.
        /// </summary>
        public static string Upper(string s)
        {
            if (string.IsNullOrEmpty(s)) return s;
            if (Current == Turkish) s = s.Replace('i', 'İ').Replace('ı', 'I');
            return s.ToUpperInvariant();
        }

        public static string GetUpper(string key) => Upper(Get(key));
        public static string FormatUpper(string key, params object[] args) => Upper(Format(key, args));

        /// <summary>Sıra: Türkçe "3.", İngilizce "1st", "2nd", "3rd", "4th" ... ("11th", "12th", "13th").</summary>
        public static string Ordinal(int n)
        {
            if (Current == Turkish) return n.ToString(CultureInfo.InvariantCulture) + ".";
            int m100 = n % 100, m10 = n % 10;
            string suf = m100 >= 11 && m100 <= 13 ? "th" : m10 == 1 ? "st" : m10 == 2 ? "nd" : m10 == 3 ? "rd" : "th";
            return n.ToString(CultureInfo.InvariantCulture) + suf;
        }
    }
}
