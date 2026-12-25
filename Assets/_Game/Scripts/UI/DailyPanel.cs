using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Dunya;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>Günün pisti: her gün başka dünya, bölüm ve araba; herkes aynı güçte. Madalya süreleri, bugünkü en iyi, kalan hak ve seri.</summary>
    public sealed class DailyPanel : MonoBehaviour
    {
        Sayfa _sayfa; RawImage _ada; TMP_Text _baslik, _para, _ad, _yer, _araba, _durum, _seri; RectTransform _seriKutu; UcluSatir _madalya; KalipDugme _yaris; int _dunya;
        public bool IsOpen => _sayfa != null && _sayfa.Acik;
        public bool CanRace => _yaris != null && _yaris.Interactable;

        public static DailyPanel Create(Transform parent)
        {
            var s = Sayfa.Kur(parent, "DailyCanvas", 22); var p = s.gameObject.AddComponent<DailyPanel>(); p._sayfa = s; p.Build(); return p;
        }

        void Build()
        {
            Stil.Foto("Gok", _sayfa.Kok, "UI/gok"); var g = _sayfa.Guvenli;
            Stil.Dugme("Geri", g, U.TopLeft, new Vector2(110f, -110f), new Vector2(133f, 133f), Ton.Koyu, null, "back", 60f, Close, 72f);
            _baslik = Stil.Sert(Stil.Yazi("Baslik", g, U.TopLeft, new Vector2(460f, -110f), new Vector2(500f, 100f), 78f, Color.white, Theme.Font.Title, TextAlignmentOptions.Left)); _para = Stil.Para(g, U.TopRight, U.TopRight, new Vector2(-44f, -44f), out _);

            const float boy = 1010f; var p = U.Rect("Panel", g, U.Bottom, U.Bottom, new Vector2(0f, 39f), new Vector2(1024f, boy)); Stil.Panel(p);
            _ad = Stil.Yazi("Ad", p, U.Top, new Vector2(0f, -88f), new Vector2(940f, 110f), 94f, Stil.Murekkep, Theme.Font.Title); _yer = Stil.Yazi("Yer", p, U.Top, new Vector2(0f, -166f), new Vector2(940f, 56f), 47f, Stil.Gri, Theme.Font.Body);
            _madalya = UcluSatir.Kur(p, U.Top, new Vector2(0f, -352f), new Vector2(900f, 290f), 160f, 44f, Stil.Murekkep, Stil.Gri);
            _araba = Stil.Yazi("Araba", p, U.Top, new Vector2(0f, -566f), new Vector2(920f, 104f), 44f, Stil.Murekkep, Theme.Font.Body); _araba.textWrappingMode = TextWrappingModes.Normal;
            _durum = Stil.Yazi("Durum", p, U.Top, new Vector2(0f, -674f), new Vector2(920f, 60f), 48f, Stil.Murekkep, Theme.Font.Bold);
            _yaris = Stil.Dugme("Yaris", p, U.Bottom, new Vector2(0f, 141f), new Vector2(944f, 183f), Ton.Sari, "-", null, 84f, Race);

            _seriKutu = U.Rect("Seri", g, U.Top, U.Top, new Vector2(0f, -205f), new Vector2(440f, 96f)); U.Shape(_seriKutu, Stil.Murekkep, Stil.Murekkep, 26f).Chamfer = true;
            Stil.Simge("flame", _seriKutu, U.Left, new Vector2(66f, 2f), 76f); _seri = Stil.Yazi("Yazi", _seriKutu, U.Left, new Vector2(270f, 1f), new Vector2(310f, 70f), 50f, Color.white, Theme.Font.Heavy, TextAlignmentOptions.Left);
            var ada = U.Rect("Ada", g, U.Center, Vector2.zero, Vector2.zero); ada.anchorMin = Vector2.zero; ada.anchorMax = Vector2.one; ada.offsetMin = new Vector2(0f, boy + 45f); ada.offsetMax = new Vector2(0f, -315f);
            var kare = U.Stretch("Resim", ada); _ada = kare.gameObject.AddComponent<RawImage>(); _ada.raycastTarget = false; var f = kare.gameObject.AddComponent<AspectRatioFitter>(); f.aspectMode = AspectRatioFitter.AspectMode.FitInParent; f.aspectRatio = 1f; ada.gameObject.AddComponent<Floaty>();
        }

        public void Open()
        {
            _sayfa.Ac(); Redraw(); Tw.Kill(_ada.transform); Tw.Scale(_ada.transform, .7f, 1f, .45f, Ease.OutBack);
            for (int i = 0; i < 3; i++) { var t = _madalya.Simge(i); Tw.Kill(t); Tw.Scale(t, .3f, 1f, .35f, Ease.OutBack, .15f + .08f * i); }
        }
        public void Close() => _sayfa.Kapat();
        public void Race() { var s = GameSession.Instance; if (s != null) SceneFlow.StartDaily(s); }

        public void Redraw()
        {
            var s = GameSession.Instance; if (s == null) return; var g = s.DailyTrack; int hak = s.DailyTries, seri = s.DailyStreak, en = s.DailyBest;
            if (_dunya != g.World) { _dunya = g.World; var eski = _ada.texture; _ada.texture = Resources.Load<Texture2D>("UI/Dunya/" + DunyaPaketi.Anahtarlar[g.World - 1] + "_ada"); if (eski != null && eski != _ada.texture) Resources.UnloadAsset(eski); }
            _baslik.text = LanguageService.Get("daily_title"); _para.text = MoneyFormat.Short(s.State.Money); _ad.text = WorldNames.World(g.World); _yer.text = WorldNames.Level(g.World, g.Level);
            _madalya.Madalyalar(g, s.DailyMedal); _araba.text = LanguageService.Format("daily_same", $"<color=#195FB4>{WorldNames.Car(g.World, Cars.Slot(g.Car))}</color> ({LanguageService.Get(Cars.Class(g.Car).NameKey)})");
            string haklar = hak > 0 ? LanguageService.Format("daily_tries", hak) : LanguageService.Get("daily_done"); _durum.text = en > 0 ? LanguageService.Format("daily_best", GoalText.Seconds(en / 1000f)) + "  ·  " + haklar : haklar;
            _seri.text = seri > 0 ? LanguageService.Format("daily_streak", seri) : LanguageService.Get("daily_streak_none"); _yaris.label.text = LanguageService.Get("main_race"); _yaris.Interactable = hak > 0;
        }
    }
}
