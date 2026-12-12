using System.Collections;
using System.Linq;
using NUnit.Framework;
using TMPro;
using UnityEngine;
using UnityEngine.TestTools;
using ApexBrake.Localization;

namespace ApexBrake.Tests.PlayMode
{
    public sealed class LocalizationTests
    {
        System.Func<string> _device;

        [SetUp] public void SetUp() { _device = LanguageService.DeviceLanguage; LanguageService.Set(LanguageService.Turkish); }
        [TearDown] public void TearDown() { LanguageService.DeviceLanguage = _device; LanguageService.Set(LanguageService.Turkish); }

        [UnityTest] public IEnumerator Initialize_Completes()
        {
            yield return LanguageService.Initialize();
            Assert.IsTrue(LanguageService.IsReady);
        }

        [UnityTest] public IEnumerator EveryKey_BothLocales_NonEmpty()
        {
            foreach (var k in LanguageService.Keys)
            {
                Assert.IsFalse(string.IsNullOrWhiteSpace(LanguageService.Get(k, LanguageService.Turkish)), k);
                Assert.IsFalse(string.IsNullOrWhiteSpace(LanguageService.Get(k, LanguageService.English)), k);
            }
            Assert.Greater(LanguageService.Keys.Count(), 40);
            yield return null;
        }

        [UnityTest] public IEnumerator Get_Tr_And_En()
        {
            Assert.AreEqual("YARIŞ", LanguageService.Get("main_race"));
            LanguageService.Set(LanguageService.English);
            Assert.AreEqual("RACE", LanguageService.Get("main_race"));
            yield return null;
        }

        [UnityTest] public IEnumerator Format_FillsArgs()
        {
            Assert.AreEqual("Bölüm 3", LanguageService.Format("main_level", 3));
            Assert.AreEqual("137 km/sa", LanguageService.Format("hud_speed", 137));
            LanguageService.Set(LanguageService.English);
            Assert.AreEqual("137 km/h", LanguageService.Format("hud_speed", 137));
            yield return null;
        }

        [UnityTest] public IEnumerator Ordinal_TrAndEn()
        {
            Assert.AreEqual("1.", LanguageService.Ordinal(1));
            LanguageService.Set(LanguageService.English);
            Assert.AreEqual("1st", LanguageService.Ordinal(1)); Assert.AreEqual("2nd", LanguageService.Ordinal(2));
            Assert.AreEqual("3rd", LanguageService.Ordinal(3)); Assert.AreEqual("4th", LanguageService.Ordinal(4));
            Assert.AreEqual("11th", LanguageService.Ordinal(11));
            yield return null;
        }

        [UnityTest] public IEnumerator MissingKey_ReturnsHashKey()
        {
            LogAssert.Expect(LogType.Warning, new System.Text.RegularExpressions.Regex("eksik anahtar"));
            Assert.AreEqual("#nope_key", LanguageService.Get("nope_key"));
            yield return null;
        }

        [UnityTest] public IEnumerator LocalizedText_UpdatesOnChange()
        {
            var go = new GameObject("T", typeof(RectTransform));
            go.AddComponent<TextMeshProUGUI>();
            var lt = go.AddComponent<LocalizedText>();
            lt.Set("res_retry");
            Assert.AreEqual("TEKRAR", go.GetComponent<TMP_Text>().text);
            LanguageService.Set(LanguageService.English);
            Assert.AreEqual("RETRY", go.GetComponent<TMP_Text>().text);
            Object.Destroy(go);
            yield return null;
        }

        [UnityTest] public IEnumerator Apply_UnsupportedDeviceLanguage_English()
        {
            LanguageService.DeviceLanguage = () => "german";
            LanguageService.Apply("");
            Assert.AreEqual(LanguageService.English, LanguageService.Current);
            yield return null;
        }

        [UnityTest] public IEnumerator Apply_TurkishDevice_Turkish()
        {
            LanguageService.Set(LanguageService.English);
            LanguageService.DeviceLanguage = () => "tr";
            LanguageService.Apply("");
            Assert.AreEqual(LanguageService.Turkish, LanguageService.Current);
            yield return null;
        }

        [UnityTest] public IEnumerator Apply_SavedLanguage_BeatsDevice()
        {
            LanguageService.DeviceLanguage = () => "tr";
            LanguageService.Apply("en");
            Assert.AreEqual(LanguageService.English, LanguageService.Current);
            yield return null;
        }

        [UnityTest] public IEnumerator Font_HasTurkishGlyphs()
        {
            var font = TMP_Settings.defaultFontAsset;
            Assert.IsNotNull(font);
            bool ok = font.HasCharacters("çğıİöşüÇĞÖŞÜ$", out var missing, true, true);
            Assert.IsTrue(ok, "eksik: " + (missing == null ? "" : string.Join(",", missing.Select(c => ((char)c).ToString()))));
            yield return null;
        }
    }
}
