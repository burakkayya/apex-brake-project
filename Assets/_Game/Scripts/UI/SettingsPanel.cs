using TMPro;
using UnityEngine;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Ayarlar penceresi: başlık ve kapat; SES bölümünde ses efektleri, müzik, titreşim (aç/kapa anahtarları); DİL bölümünde
    /// TR | EN seçici; altta sürüm. Ortada hafifçe büyüyerek açılır; karartmaya dokununca kapanır.
    /// </summary>
    public sealed class SettingsPanel : MonoBehaviour
    {
        UiModal _modal;
        TMP_Text _title, _sound, _music, _vibe, _audioHeader, _langHeader, _version;
        ToggleSwitch _tSound, _tMusic, _tVibe;
        SegmentedControl _lang;
        public bool IsOpen => _modal != null && _modal.IsOpen;

        public static SettingsPanel Create(Transform parent, int order = 30)
        {
            var host = new GameObject("Settings");
            host.transform.SetParent(parent, false);
            var p = host.AddComponent<SettingsPanel>();
            p.Build(parent, order);
            return p;
        }

        void Build(Transform parent, int order)
        {
            _modal = UiModal.Create(transform, "SettingsCanvas", order, new Vector2(920f, 900f), true);
            var card = _modal.card;
            _title = U.Text("Title", card, U.TopLeft, new Vector2(56f + 280f, -78f), new Vector2(560f, 80f), 60f, Theme.Font.Title, Theme.Style.Plain, TextAlignmentOptions.Left);
            _title.characterSpacing = 2f;
            U.IconButton("Close", card, U.TopRight, new Vector2(-48f - 40f, -78f), 80f, Theme.IcClose, Close);
            U.Shape("HeaderLine", card, U.Top, new Vector2(0f, -150f), new Vector2(920f, 2f), Theme.Stroke, Theme.Stroke, 0f).Feather = 0.5f;

            _audioHeader = U.Caption("AudioHeader", card, U.TopLeft, new Vector2(56f + 300f, -206f), new Vector2(600f, 36f), "", 24f, TextAlignmentOptions.Left, Theme.Text3);
            _sound = Row(card, "Sound", -290f, Theme.IcVolume, out _tSound, on => GameSettings.SoundOn = on);
            _music = Row(card, "Music", -410f, Theme.IcMusic, out _tMusic, on => GameSettings.MusicOn = on);
            _vibe = Row(card, "Vibe", -530f, Theme.IcVibration, out _tVibe, on => { GameSettings.VibrationOn = on; if (on) Haptics.Pulse(0.8f); });

            _langHeader = U.Caption("LangHeader", card, U.TopLeft, new Vector2(56f + 300f, -646f), new Vector2(600f, 36f), "", 24f, TextAlignmentOptions.Left, Theme.Text3);
            _lang = U.Segmented("Lang", card, U.Top, new Vector2(0f, -746f), new Vector2(808f, 100f), new[] { "TÜRKÇE", "ENGLISH" },
                i => SetLang(i == 0 ? LanguageService.Turkish : LanguageService.English));

            _version = U.Caption("Version", card, U.Bottom, new Vector2(0f, 48f), new Vector2(800f, 32f), "", 22f, TextAlignmentOptions.Center, Theme.Text3, 6f);
        }

        TMP_Text Row(RectTransform card, string name, float y, string icon, out ToggleSwitch toggle, System.Action<bool> set)
        {
            var row = U.Rect(name, card, U.Top, new Vector2(0f, y), new Vector2(808f, 104f));
            var bg = U.Shape(row, new Color(1f, 1f, 1f, 0.04f), new Color(1f, 1f, 1f, 0.025f), 12f);
            bg.Chamfer = true; bg.SetOutline(2f, Theme.Stroke, new Color(1f, 1f, 1f, 0.03f));
            var ib = U.Rect("IconBox", row, U.Left, new Vector2(28f + 32f, 0f), new Vector2(64f, 64f));
            var ibs = U.Shape(ib, new Color(1f, 1f, 1f, 0.07f), new Color(1f, 1f, 1f, 0.04f), 10f); ibs.Chamfer = true;
            U.Icon("Icon", ib, U.Center, Vector2.zero, 38f, icon, Theme.Text2);
            var label = U.Text("Label", row, U.Left, new Vector2(116f + 230f, 1f), new Vector2(460f, 70f), 40f, Theme.Font.Body, Theme.Style.Plain, TextAlignmentOptions.Left);
            toggle = U.Toggle("Toggle", row, U.Right, new Vector2(-28f - 68f, 0f), set);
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
            Redraw();
            _modal.Open();
        }

        public void Close() => _modal.Close();

        void Redraw()
        {
            _title.text = LanguageService.Get("set_title");
            _sound.text = LanguageService.Get("set_sound");
            _music.text = LanguageService.Get("set_music");
            _vibe.text = LanguageService.Get("set_vibration");
            _audioHeader.text = LanguageService.GetUpper("set_audio");
            _langHeader.text = LanguageService.GetUpper("set_lang_label");
            _version.text = "Apex Brake  ·  v" + Application.version;
            _tSound.Set(GameSettings.SoundOn, false);
            _tMusic.Set(GameSettings.MusicOn, false);
            _tVibe.Set(GameSettings.VibrationOn, false);
            _lang.Set(LanguageService.Current == LanguageService.Turkish ? 0 : 1, _modal.IsOpen);
        }
    }
}
