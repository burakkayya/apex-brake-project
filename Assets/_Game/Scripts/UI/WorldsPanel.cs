using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Dunya;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>Dünyalar: üstte seçilen dünyanın adası, altta adı, durumu ve 17 dünyanın kartları. Açık dünyada BÖLÜMLERİ AÇ haritaya götürür.</summary>
    public sealed class WorldsPanel : MonoBehaviour
    {
        const int Sutun = 6;
        sealed class Kart { public UiFoto Cerceve, Resim; public RawImage Kilit; public Vurus Vurus; public Button Dugme; }

        MainScreen _owner; Sayfa _sayfa; RawImage _ada; TMP_Text _baslik, _para, _ad, _durum; KalipDugme _ac;
        readonly Kart[] _kart = new Kart[DunyaPaketi.Anahtarlar.Length];
        int _secili = 1;

        public bool IsOpen => _sayfa != null && _sayfa.Acik;
        public int Selected => _secili;

        public static WorldsPanel Create(Transform parent, MainScreen owner)
        {
            var s = Sayfa.Kur(parent, "WorldsCanvas", 18); var p = s.gameObject.AddComponent<WorldsPanel>(); p._owner = owner; p._sayfa = s; p.Build(); return p;
        }

        void Build()
        {
            Stil.Foto("Gok", _sayfa.Kok, "UI/gok"); var g = _sayfa.Guvenli;
            Stil.Dugme("Geri", g, U.TopLeft, new Vector2(44f + 66f, -44f - 66f), new Vector2(133f, 133f), Ton.Koyu, null, "back", 60f, Close, 72f);
            _baslik = Stil.Sert(Stil.Yazi("Baslik", g, U.TopLeft, new Vector2(210f + 250f, -110f), new Vector2(500f, 100f), 78f, Color.white, Theme.Font.Title, TextAlignmentOptions.Left)); _para = Stil.Para(g, U.TopRight, U.TopRight, new Vector2(-44f, -44f), out _);

            // alt panel: ad, durum, kartlar, düğme
            const float boy = 1080f; var p = U.Rect("Panel", g, U.Bottom, U.Bottom, new Vector2(0f, 39f), new Vector2(1024f, boy)); Stil.Panel(p);
            _ad = Stil.Yazi("Ad", p, U.Top, new Vector2(0f, -90f), new Vector2(940f, 110f), 94f, Stil.Murekkep, Theme.Font.Title); _durum = Stil.Yazi("Durum", p, U.Top, new Vector2(0f, -166f), new Vector2(940f, 56f), 47f, Stil.Gri, Theme.Font.Body);
            const float en = 142f, yuk = 172f, ara = 19f;
            for (int i = 0; i < _kart.Length; i++)
            {
                int d = i + 1; var k = _kart[i] = new Kart(); var rt = U.Rect(DunyaPaketi.Anahtarlar[i], p, U.Top, new Vector2((i % Sutun - (Sutun - 1) * .5f) * (en + ara), -304f - i / Sutun * (yuk + ara)), new Vector2(en, yuk));
                k.Cerceve = rt.gameObject.AddComponent<UiFoto>(); k.Cerceve.Doku = Texture2D.whiteTexture; k.Cerceve.Kesik = 22f; k.Vurus = rt.gameObject.AddComponent<Vurus>();
                k.Resim = Stil.Foto("Resim", rt, "UI/Dunya/" + DunyaPaketi.Anahtarlar[i] + "_kart"); k.Resim.Kesik = 19f; var ic = (RectTransform)k.Resim.transform; ic.offsetMin = Vector2.one * 8f; ic.offsetMax = Vector2.one * -8f;
                k.Kilit = Stil.Simge("lock_sari", rt, U.BottomRight, new Vector2(-40f, 42f), 60f); k.Dugme = rt.gameObject.AddComponent<Button>(); k.Dugme.targetGraphic = k.Cerceve; k.Dugme.transition = Selectable.Transition.None; k.Dugme.onClick.AddListener(() => { UiFeedback.Tap(); Sec(d); });
            }
            _ac = Stil.Dugme("Ac", p, U.Bottom, new Vector2(0f, 50f + 91f), new Vector2(944f, 183f), Ton.Sari, "-", "lock", 72f, OpenLevels);

            var ada = U.Rect("Ada", g, U.Center, Vector2.zero, Vector2.zero); ada.anchorMin = Vector2.zero; ada.anchorMax = Vector2.one; ada.offsetMin = new Vector2(0f, boy + 50f); ada.offsetMax = new Vector2(0f, -190f);
            var kare = U.Stretch("Resim", ada); _ada = kare.gameObject.AddComponent<RawImage>(); _ada.raycastTarget = false; var f = kare.gameObject.AddComponent<AspectRatioFitter>(); f.aspectMode = AspectRatioFitter.AspectMode.FitInParent; f.aspectRatio = 1f;
            ada.gameObject.AddComponent<Floaty>();
        }

        public void Open()
        {
            var s = GameSession.Instance; _secili = s != null ? s.SelectedWorld : 1; _sayfa.Ac(-260f); Redraw(); AdaGir();
            for (int i = 0; i < _kart.Length; i++) { var t = _kart[i].Resim.transform; Tw.Kill(t); Tw.Scale(t, .75f, 1f, .3f, Ease.OutBack, .08f + .02f * i); }
        }

        public void Close() => _sayfa.Kapat(-260f);

        /// <summary>Dünyayı gösterir; kilitliyse yalnız bakılır.</summary>
        public void Sec(int dunya) { if (dunya == _secili) return; _secili = Mathf.Clamp(dunya, 1, _kart.Length); Redraw(); AdaGir(); }

        /// <summary>Seçilen dünya açıksa ona geçer ve haritasını açar.</summary>
        public void OpenLevels()
        {
            var s = GameSession.Instance; if (s == null || !Progression.WorldOpen(s.State, _secili)) return;
            s.SelectedWorld = _secili; _owner.Map.Open(); Close();
        }

        void AdaGir() { var t = _ada.transform; Tw.Kill(t); Tw.Scale(t, .7f, 1f, .45f, Ease.OutBack); }

        public void Redraw()
        {
            var s = GameSession.Instance; if (s == null) return; var w = s.State.Worlds[_secili - 1]; bool acik = Progression.WorldOpen(s.State, _secili); int n = 0; foreach (int r in w.BestRank) if (r == 1) n++;
            var eski = _ada.texture; _ada.texture = Resources.Load<Texture2D>("UI/Dunya/" + DunyaPaketi.Anahtarlar[_secili - 1] + "_ada"); if (eski != null && eski != _ada.texture) Resources.UnloadAsset(eski);
            _baslik.text = LanguageService.Get("worlds_title"); _para.text = MoneyFormat.Short(s.State.Money);
            _ad.text = WorldNames.World(_secili); _durum.text = acik ? LanguageService.Format("worlds_progress", n, Progression.LevelsPerWorld, w.StarCount) : LanguageService.Format("worlds_need", WorldNames.World(_secili - 1));
            _ac.label.text = LanguageService.Get(acik ? "worlds_open" : "worlds_locked"); Stil.Degistir(_ac.simge, acik ? "map" : "lock"); _ac.Interactable = acik;
            for (int i = 0; i < _kart.Length; i++)
            {
                var k = _kart[i]; bool a = Progression.WorldOpen(s.State, i + 1), sec = i + 1 == _secili; k.Kilit.gameObject.SetActive(!a); k.Resim.color = a ? Color.white : new Color(.62f, .66f, .78f);
                k.Cerceve.color = sec ? UiKalip.Renk(Ton.Sari, 1) : a ? UiKalip.Renk(Ton.Buz, 3) : Stil.Murekkep; if (k.Vurus.enabled != sec) { k.Vurus.enabled = sec; k.Cerceve.transform.localScale = Vector3.one; }
            }
        }
    }
}
