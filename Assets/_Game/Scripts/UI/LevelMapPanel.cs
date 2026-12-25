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
    /// <summary>
    /// Bölüm haritası: dünyanın tepeden görünüşünde kıvrılan yol, on altıgen durak (kazanılan yeşil, sıradaki sarı, kilitli mavi, patron kırmızı),
    /// altlarında alınan yıldızlar. Durağa dokununca bölüm seçilir; alttaki panelde üç hedefi görünür ve yarış başlar. Resim ve duraklar aynı ölçüdedir (390 × 844 çizim).
    /// </summary>
    public sealed class LevelMapPanel : MonoBehaviour
    {
        const float W = 390f, H = 844f, AltBoy = 458f;
        sealed class Durak { public RectTransform Rt; public UiTas Tas, Golge; public Halka Halka; public Vurus Vurus; public TMP_Text No, Ad; public RawImage Kilit; public readonly RawImage[] Yildiz = new RawImage[3]; }

        MainScreen _owner; Sayfa _sayfa; UiFoto _resim; ScrollRect _kaydir; RectTransform _icerik, _alt;
        TMP_Text _dunya, _sayi, _para, _bolum, _ad; readonly RawImage[] _hedefS = new RawImage[3]; readonly TMP_Text[] _hedefY = new TMP_Text[3]; KalipDugme _yaris; float _sonBoy, _odak = -1f; int _resimDunya;
        readonly Durak[] _d = new Durak[Progression.LevelsPerWorld];

        public bool IsOpen => _sayfa != null && _sayfa.Acik;

        public static LevelMapPanel Create(Transform parent, MainScreen owner)
        {
            var s = Sayfa.Kur(parent, "MapCanvas", 20); var p = s.gameObject.AddComponent<LevelMapPanel>(); p._owner = owner; p._sayfa = s; p.Build(); return p;
        }

        /// <summary>Durağın çizimdeki yeri: alttan üste, soldan sağa kıvrılır.</summary>
        public static Vector2 Yer(int i) { int r = i / 2, k = i % 2; return new Vector2(98f + (r % 2 == 0 ? k : 1 - k) * 194f, 640f - r * 116f); }

        void Build()
        {
            var g = _sayfa.Guvenli;
            var gor = U.Stretch("Gorunum", _sayfa.Kok); gor.gameObject.AddComponent<RectMask2D>(); Stil.Dokunma(gor);
            _icerik = U.Rect("Icerik", gor, U.Top, U.Top, Vector2.zero, Vector2.zero); _icerik.anchorMin = new Vector2(0f, 1f); _icerik.anchorMax = new Vector2(1f, 1f); _icerik.sizeDelta = new Vector2(0f, 2337f);
            _resim = Stil.Foto("Harita", _icerik, null);
            _kaydir = gor.gameObject.AddComponent<ScrollRect>(); _kaydir.horizontal = false; _kaydir.content = _icerik; _kaydir.viewport = gor; _kaydir.movementType = ScrollRect.MovementType.Clamped; _kaydir.scrollSensitivity = 40f; _kaydir.decelerationRate = .12f;
            for (int i = 0; i < _d.Length; i++)
            {
                int no = i + 1; var y = Yer(i); var d = _d[i] = new Durak(); d.Rt = U.Rect("Durak" + no, _icerik, new Vector2(y.x / W, 1f - y.y / H), Vector2.zero, new Vector2(244f, 244f)); Stil.Dokunma(d.Rt);
                var h = U.Rect("Halka", d.Rt, U.Center, Vector2.zero, new Vector2(244f, 244f)).gameObject.AddComponent<UiTas>(); h.Duz = true; h.raycastTarget = false; d.Halka = h.gameObject.AddComponent<Halka>();
                d.Golge = U.Rect("Golge", d.Rt, U.Center, new Vector2(0f, -11f), new Vector2(200f, 200f)).gameObject.AddComponent<UiTas>(); d.Golge.Duz = true; d.Golge.Ton = Ton.Koyu; d.Golge.color = new Color(.7f, .7f, .7f, .5f); d.Golge.raycastTarget = false;
                d.Tas = Stil.Tas("Tas", d.Rt, U.Center, Vector2.zero, 200f, Ton.Mavi, out d.No); d.Vurus = d.Tas.gameObject.AddComponent<Vurus>(); d.Kilit = Stil.Simge("lock", d.Tas.transform, U.Center, new Vector2(0f, 4f), 74f);
                d.Ad = Stil.Etiket("Ad", d.Rt, U.Center, U.Top, new Vector2(0f, -96f), 62f, 41f, Color.white); d.Ad.transform.parent.GetComponent<EtiketEni>().bosluk = 56f;
                for (int k = 0; k < 3; k++) d.Yildiz[k] = Stil.Simge("star_bos", d.Rt, U.Center, Vector2.zero, k == 1 ? 58f : 50f);
                var b = d.Rt.gameObject.AddComponent<Button>(); b.transition = Selectable.Transition.None; b.onClick.AddListener(() => { UiFeedback.Tap(); Pick(no); });
            }

            var ust = U.Stretch("Ust", _sayfa.Kok); ust.anchorMin = new Vector2(0f, g.anchorMax.y); ust.offsetMin = new Vector2(0f, -214f); ust.offsetMax = Vector2.zero; U.Shape(ust, UiKalip.Renk(Ton.Koyu, 1), UiKalip.Renk(Ton.Koyu, 1), 0f, 0f, true).Feather = 0f;
            U.Shape(U.Rect("Cizgi", ust, U.Bottom, U.Bottom, Vector2.zero, new Vector2(3000f, 17f)), UiKalip.Renk(Ton.Koyu, 3), UiKalip.Renk(Ton.Koyu, 3), 0f).Feather = 0f;
            Stil.Dugme("Geri", g, U.TopLeft, new Vector2(44f + 66f, -33f - 66f), new Vector2(133f, 133f), Ton.Koyu, null, "back", 60f, Close, 72f);
            _dunya = Stil.Yazi("Dunya", g, U.TopLeft, new Vector2(206f + 260f, -78f), new Vector2(520f, 88f), 78f, Color.white, Theme.Font.Title, TextAlignmentOptions.Left); _sayi = Stil.Yazi("Sayi", g, U.TopLeft, new Vector2(206f + 260f, -141f), new Vector2(520f, 50f), 41f, Stil.Soluk, Theme.Font.Body, TextAlignmentOptions.Left);
            _para = Stil.Para(g, U.TopRight, U.TopRight, new Vector2(-44f, -33f), out _);

            _alt = U.Rect("Alt", g, U.Bottom, U.Bottom, new Vector2(0f, 40f), new Vector2(1014f, AltBoy)); Stil.Panel(_alt);
            _bolum = Stil.Yazi("Bolum", _alt, U.TopLeft, new Vector2(55f + 225f, -92f), new Vector2(450f, 90f), 72f, Stil.Murekkep, Theme.Font.Title, TextAlignmentOptions.Left); _ad = Stil.Yazi("Ad", _alt, U.TopLeft, new Vector2(55f + 225f, -164f), new Vector2(450f, 60f), 44f, Stil.Gri, Theme.Font.Body, TextAlignmentOptions.Left);
            for (int i = 0; i < 3; i++) { float y = 178f - i * 64f; _hedefS[i] = Stil.Simge("star_bos", _alt, U.BottomLeft, new Vector2(84f, y), 54f); _hedefY[i] = Stil.Yazi("Hedef", _alt, U.BottomLeft, new Vector2(132f + 420f, y), new Vector2(840f, 56f), 44f, Stil.Murekkep, Theme.Font.Bold, TextAlignmentOptions.Left); }
            _yaris = Stil.Dugme("Yaris", _alt, U.TopRight, new Vector2(-39f - 232f, -130f), new Vector2(465f, 183f), Ton.Sari, "-", null, 78f, () => _owner.PressRace());
        }

        public void Open()
        {
            _owner.Binilebilir(); _sayfa.Ac(); Redraw(); _sonBoy = 0f; _odak = Yer(_owner.ViewLevel - 1).y / H; LateUpdate();
            for (int i = 0; i < _d.Length; i++) { Tw.Kill(_d[i].Rt); Tw.Scale(_d[i].Rt, 0f, 1f, .35f, Ease.OutBack, .1f + i * .045f); }
            Tw.Kill(_alt); Tw.Move(_alt, new Vector2(0f, -AltBoy), new Vector2(0f, 40f), .4f, Ease.OutBack, .3f);
        }

        public void Close() => _sayfa.Kapat();

        void LateUpdate()
        {
            var v = _kaydir.viewport.rect; if (v.height < 1f) return; float boy = Mathf.Max(v.height, v.width * H / W);
            if (!Mathf.Approximately(boy, _sonBoy)) { _sonBoy = boy; _icerik.sizeDelta = new Vector2(0f, boy); }
            if (_odak >= 0f) { float fazla = boy - v.height; _kaydir.verticalNormalizedPosition = fazla > 1f ? 1f - Mathf.Clamp01((_odak * boy - v.height * .5f) / fazla) : 1f; _odak = -1f; }
        }

        void Pick(int level)
        {
            var s = GameSession.Instance;
            if (s == null || !Progression.CanPlay(s.State, level)) { Tw.Shake(_d[level - 1].Rt, 12f, .3f); return; }
            _owner.Select(level); Redraw();
            var t = _d[level - 1].Rt; Tw.Kill(t); Tw.Scale(t, 1.18f, 1f, .3f, Ease.OutBack); Tw.Kill(_yaris.transform); Tw.Scale(_yaris.transform, 1.05f, 1f, .3f, Ease.OutBack);
        }

        public void Redraw()
        {
            var s = GameSession.Instance; if (s == null) return; var st = s.State; int dunya = st.World, sec = _owner.ViewLevel, n = 0; foreach (int r in st.BestRank) if (r == 1) n++;
            if (_resimDunya != dunya) { _resimDunya = dunya; Stil.Resim(_resim, "UI/Dunya/" + DunyaPaketi.Anahtarlar[dunya - 1] + "_harita"); }
            _dunya.text = LanguageService.Upper(WorldNames.World(dunya)); _sayi.text = LanguageService.Format("worlds_progress", n, Progression.LevelsPerWorld, st.Worlds[dunya - 1].StarCount); _para.text = MoneyFormat.Short(st.Money);
            for (int i = 0; i < _d.Length; i++)
            {
                var d = _d[i]; bool acik = Progression.CanPlay(st, i + 1), secili = i + 1 == sec, won = st.BestRank[i] == 1; float b = secili ? 244f : acik ? 183f : 166f;
                bool patron = LevelCatalog.IsBoss(i + 1); d.Tas.Ton = secili ? Ton.Sari : won ? Ton.Yesil : patron ? Ton.Kirmizi : acik ? Ton.Buz : Ton.Mavi; ((RectTransform)d.Tas.transform).sizeDelta = d.Golge.rectTransform.sizeDelta = Vector2.one * b;
                d.No.text = acik ? (i + 1).ToString() : ""; d.No.fontSize = b * .5f; d.No.color = UiKalip.Yazi(d.Tas.Ton); d.Kilit.gameObject.SetActive(!acik);
                d.Halka.gameObject.SetActive(secili); d.Vurus.enabled = secili; if (!secili) d.Tas.transform.localScale = Vector3.one;
                d.Ad.text = WorldNames.Level(dunya, i + 1); d.Ad.color = acik ? Color.white : Stil.Soluk; ((RectTransform)d.Ad.transform.parent).anchoredPosition = new Vector2(0f, -b * .5f - 2f);
                bool goster = acik && (st.BestRank[i] > 0 || secili); for (int k = 0; k < 3; k++) { var y = d.Yildiz[k]; y.gameObject.SetActive(goster); if (!goster) continue; Stil.Degistir(y, (st.Stars[i] >> k & 1) != 0 ? "star" : "star_bos"); y.rectTransform.anchoredPosition = new Vector2((k - 1) * 54f, b * .5f + (k == 1 ? 14f : 2f)); }
            }
            var h = Goals.For(s.Balance, dunya, sec); string[] hy = { LanguageService.Get("goal_win"), GoalText.Time(h), GoalText.Task(h) }; int sure = st.BestTime[sec - 1]; if (sure > 0) hy[1] += $"  <color=#56638C>({GoalText.Seconds(sure / 1000f)})</color>";
            for (int k = 0; k < 3; k++) { Stil.Degistir(_hedefS[k], (st.Stars[sec - 1] >> k & 1) != 0 ? "star" : "star_bos"); _hedefY[k].text = hy[k]; }
            if (LevelCatalog.IsBoss(sec)) hy[0] = _hedefY[0].text = Cars.Owned(st, Cars.Id(dunya, Cars.BossSlot)) ? LanguageService.Format("goal_beat", Rivals.Get(dunya, 0).Name) : LanguageService.Get("boss_prize");
            _bolum.text = LevelCatalog.IsBoss(sec) ? Rivals.Get(dunya, 0).Name : LanguageService.Format("main_level", sec); int en = st.BestRank[sec - 1]; _ad.text = (LevelCatalog.IsBoss(sec) ? LanguageService.Format("boss_sub", WorldNames.World(dunya)) : WorldNames.Level(dunya, sec)) + (en > 0 ? "  ·  " + LanguageService.Ordinal(en) : ""); _yaris.label.text = LanguageService.Get("main_race"); _yaris.Interactable = _owner.CanRace;
        }
    }
}
