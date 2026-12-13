using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>Ayarlar penceresi: ses efektleri, müzik, titreşim (aç/kapa) ve dil (TR/EN). Ortadan büyüyerek açılır.</summary>
    public sealed class SettingsPanel : MonoBehaviour
    {
        RectTransform _card;
        CanvasGroup _dim;
        TMP_Text _title, _sound, _music, _vibe, _lang;
        ToggleSwitch _tSound, _tMusic, _tVibe;
        ArcadeButton _tr, _en;
        public bool IsOpen { get; private set; }

        public static SettingsPanel Create(Transform parent, int order = 30)
        {
            var canvas = U.Canvas("SettingsCanvas", parent, order);
            var p = canvas.gameObject.AddComponent<SettingsPanel>();
            p.Build(canvas);
            canvas.gameObject.SetActive(false);
            return p;
        }

        void Build(Canvas canvas)
        {
            var dimRt = U.Stretch("Dim", canvas.transform);
            var dimShape = U.Shape(dimRt, new Color(0.02f, 0.02f, 0.08f, 0.75f), new Color(0.02f, 0.02f, 0.08f, 0.85f), 0f, 0f, true);
            dimShape.Feather = 0f;
            dimRt.gameObject.AddComponent<Button>().onClick.AddListener(Close);
            _dim = U.Group(dimRt.gameObject);
            var safe = U.SafeArea(canvas);

            _card = U.Rect("Card", safe, U.Center, Vector2.zero, new Vector2(900f, 880f));
            var shape = U.Panel(_card, 44f, 0f, true);
            shape.SetGradient(Theme.Hex(0x2A2585, 0.98f), Theme.Hex(0x121646, 0.98f));
            var header = U.Rect("Header", _card, U.Top, new Vector2(0f, -10f), new Vector2(900f, 150f));
            header.pivot = U.Top;
            var hs = U.Shape(header, Theme.Hex(0x5B6CFF, 0.5f), Theme.Hex(0x5B6CFF, 0.0f), 44f);
            hs.Feather = 0f;
            U.Icon("Gear", _card, U.Top, new Vector2(-260f, -90f), 70f, Theme.IcSettings, Theme.Cyan);
            _title = U.Text("Title", _card, U.Top, new Vector2(20f, -90f), new Vector2(560f, 110f), 80f, Theme.Font.Title, Theme.Style.Outline);
            U.Button("Close", _card, U.TopRight, new Vector2(-70f, -70f), new Vector2(96f, 96f), BtnStyle.Danger, null, Theme.IcClose, 56f, 0f, 48f, Close);

            _sound = Row("Sound", -270f, Theme.IcVolume, out _tSound, on => GameSettings.SoundOn = on);
            _music = Row("Music", -420f, Theme.IcMusic, out _tMusic, on => GameSettings.MusicOn = on);
            _vibe = Row("Vibe", -570f, Theme.IcVibration, out _tVibe, on => { GameSettings.VibrationOn = on; if (on) Haptics.Pulse(0.8f); });

            var langRow = U.Rect("LangRow", _card, U.Top, new Vector2(0f, -760f), new Vector2(800f, 130f));
            U.Icon("Icon", langRow, U.Left, new Vector2(60f, 0f), 64f, Theme.IcLanguage, Theme.Cyan);
            _lang = U.Text("Label", langRow, U.Left, new Vector2(320f, 0f), new Vector2(420f, 80f), 52f, Theme.Font.Bold, Theme.Style.Plain, TextAlignmentOptions.Left);
            _tr = U.Button("TR", langRow, U.Right, new Vector2(-260f, 0f), new Vector2(150f, 96f), BtnStyle.Primary, "TR", null, 50f, 12f, 30f, () => SetLang(LanguageService.Turkish));
            _en = U.Button("EN", langRow, U.Right, new Vector2(-90f, 0f), new Vector2(150f, 96f), BtnStyle.Dark, "EN", null, 50f, 12f, 30f, () => SetLang(LanguageService.English));
        }

        TMP_Text Row(string name, float y, string icon, out ToggleSwitch toggle, System.Action<bool> set)
        {
            var row = U.Rect(name, _card, U.Top, new Vector2(0f, y), new Vector2(800f, 130f));
            var bg = U.Shape(row, new Color(1f, 1f, 1f, 0.06f), new Color(1f, 1f, 1f, 0.03f), 30f);
            bg.Feather = 2f;
            U.Icon("Icon", row, U.Left, new Vector2(60f, 0f), 64f, icon, Theme.Cyan);
            var label = U.Text("Label", row, U.Left, new Vector2(320f, 0f), new Vector2(420f, 80f), 52f, Theme.Font.Bold, Theme.Style.Plain, TextAlignmentOptions.Left);
            toggle = U.Toggle("Toggle", row, U.Right, new Vector2(-110f, 0f), set);
            return label;
        }

        void SetLang(string code)
        {
            var s = GameSession.Instance;
            if (s != null) s.SetLanguage(code); else LanguageService.Set(code);
            Redraw();
        }

        public void Open()
        {
            gameObject.SetActive(true);
            IsOpen = true;
            Redraw();
            Tw.Fade(_dim, 0f, 1f, 0.2f);
            Tw.Scale(_card, 0.6f, 1f, 0.4f, Ease.OutBack);
            U.Group(_card.gameObject).alpha = 1f;
        }

        public void Close()
        {
            if (!IsOpen) return;
            IsOpen = false;
            Tw.Fade(_dim, 1f, 0f, 0.18f);
            Tw.Scale(_card, 1f, 0.7f, 0.18f, Ease.InBack).OnComplete(() => { if (this != null) gameObject.SetActive(false); });
        }

        void Redraw()
        {
            _title.text = LanguageService.Get("set_title");
            _sound.text = LanguageService.Get("set_sound");
            _music.text = LanguageService.Get("set_music");
            _vibe.text = LanguageService.Get("set_vibration");
            _lang.text = LanguageService.Get("set_lang_label");
            _tSound.Set(GameSettings.SoundOn, false);
            _tMusic.Set(GameSettings.MusicOn, false);
            _tVibe.Set(GameSettings.VibrationOn, false);
            bool tr = LanguageService.Current == LanguageService.Turkish;
            _tr.SetStyle(tr ? BtnStyle.Primary : BtnStyle.Dark);
            _en.SetStyle(tr ? BtnStyle.Dark : BtnStyle.Primary);
        }
    }
}
