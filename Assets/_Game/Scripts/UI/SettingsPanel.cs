using TMPro;
using UnityEngine;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>Ayarlar sayfası: logo, ses efektleri, müzik, titreşim, sakin görüntü anahtarları ve dil seçimi.</summary>
    public sealed class SettingsPanel : MonoBehaviour
    {
        Sayfa _sayfa; TMP_Text _baslik, _ses, _muzik, _titresim, _sakin, _dil, _surum; KalipAnahtar _aSes, _aMuzik, _aTitresim, _aSakin; KalipDugme _tr, _en;
        public bool IsOpen => _sayfa != null && _sayfa.Acik;

        public static SettingsPanel Create(Transform parent, int order = 30)
        {
            var s = Sayfa.Kur(parent, "SettingsCanvas", order); var p = s.gameObject.AddComponent<SettingsPanel>(); p._sayfa = s; p.Build(); return p;
        }

        void Build()
        {
            Stil.Foto("Gok", _sayfa.Kok, "UI/gok"); var g = _sayfa.Guvenli;
            Stil.Dugme("Geri", g, U.TopLeft, new Vector2(44f + 66f, -44f - 66f), new Vector2(133f, 133f), Ton.Koyu, null, "back", 60f, Close, 72f);
            _baslik = Stil.Sert(Stil.Yazi("Baslik", g, U.TopLeft, new Vector2(210f + 350f, -110f), new Vector2(700f, 100f), 78f, Color.white, Theme.Font.Title, TextAlignmentOptions.Left));
            var ust = U.Rect("LogoAlani", g, U.Center, Vector2.zero, Vector2.zero); ust.anchorMin = Vector2.zero; ust.anchorMax = Vector2.one; ust.offsetMin = new Vector2(0f, 1215f); ust.offsetMax = new Vector2(0f, -200f); Stil.Logo(ust, U.Center, Vector2.zero, 500f, false);

            _ses = Satir(g, 1112f, "sound_mavi", v => GameSettings.SoundOn = v, out _aSes); _muzik = Satir(g, 917f, "music_mavi", v => GameSettings.MusicOn = v, out _aMuzik); _titresim = Satir(g, 722f, "buzz_mavi", v => { GameSettings.VibrationOn = v; if (v) Haptics.Pulse(.8f); }, out _aTitresim); _sakin = Satir(g, 527f, "eye_mavi", v => GameSettings.CalmOn = v, out _aSakin);
            var d = U.Rect("Dil", g, U.Bottom, new Vector2(0f, 252f), new Vector2(992f, 330f)); Stil.Panel(d);
            _dil = Stil.Yazi("Yazi", d, U.TopLeft, new Vector2(55f + 300f, -74f), new Vector2(600f, 80f), 58f, Stil.Murekkep, Theme.Font.Bold, TextAlignmentOptions.Left);
            _tr = Stil.Dugme("Turkce", d, U.Bottom, new Vector2(-229f, 50f + 75f), new Vector2(434f, 150f), Ton.Sari, "Türkçe", null, 55f, () => SetLang(LanguageService.Turkish)); _en = Stil.Dugme("Ingilizce", d, U.Bottom, new Vector2(229f, 50f + 75f), new Vector2(434f, 150f), Ton.Buz, "English", null, 55f, () => SetLang(LanguageService.English));
            _surum = Stil.Yazi("Surum", g, U.Bottom, new Vector2(0f, 48f), new Vector2(800f, 44f), 34f, Color.white, Theme.Font.Body);
        }

        TMP_Text Satir(RectTransform g, float y, string simge, System.Action<bool> yaz, out KalipAnahtar a)
        {
            var r = U.Rect(simge, g, U.Bottom, new Vector2(0f, y), new Vector2(992f, 172f)); Stil.Panel(r); Stil.Simge(simge, r, U.Left, new Vector2(108f, 4f), 98f);
            a = KalipAnahtar.Kur("Anahtar", r, U.Right, new Vector2(-44f - 116f, 4f), yaz); return Stil.Yazi("Yazi", r, U.Left, new Vector2(195f + 250f, 4f), new Vector2(500f, 90f), 58f, Stil.Murekkep, Theme.Font.Bold, TextAlignmentOptions.Left);
        }

        void SetLang(string code)
        {
            var s = GameSession.Instance;
            if (s != null) s.SetLanguage(code); else LanguageService.Set(code);
            Redraw();
        }

        public void Open() { Redraw(); _sayfa.Ac(); }
        public void Close() => _sayfa.Kapat();

        void Redraw()
        {
            _baslik.text = LanguageService.Get("set_title"); _ses.text = LanguageService.Get("set_sound"); _muzik.text = LanguageService.Get("set_music"); _titresim.text = LanguageService.Get("set_vibration"); _sakin.text = LanguageService.Get("set_calm"); _dil.text = LanguageService.Get("set_lang_label"); _surum.text = "Apex Brake  ·  v" + Application.version;
            _aSes.Ayarla(GameSettings.SoundOn, false); _aMuzik.Ayarla(GameSettings.MusicOn, false); _aTitresim.Ayarla(GameSettings.VibrationOn, false); _aSakin.Ayarla(GameSettings.CalmOn, false);
            bool tr = LanguageService.Current == LanguageService.Turkish; _tr.Ton = tr ? Ton.Sari : Ton.Buz; _en.Ton = tr ? Ton.Buz : Ton.Sari;
        }
    }
}
