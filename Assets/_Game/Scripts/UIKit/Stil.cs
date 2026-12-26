using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ApexBrake.UIKit
{
    /// <summary>Kalıp düğme: kalın alt kenarlı gövde, simge ve etiket birlikte ortalanır; basınca aşağı iner.</summary>
    public sealed class KalipDugme : MonoBehaviour
    {
        public Button button; public UiKalip govde; public TMP_Text label; public RawImage simge;
        [SerializeField] Ton _ton; string _yazi; float _en;

        public Ton Ton { get => _ton; set { _ton = value; Boya(); } }
        public bool Interactable { get => button.interactable; set { button.interactable = value; Boya(); } }
        void Boya() { var t = button.interactable ? _ton : Ton.Pasif; govde.Ton = t; if (label != null) label.color = UiKalip.Yazi(t); }
        public void Yerlestir() { _yazi = null; LateUpdate(); }

        void LateUpdate()
        {
            if (label == null || simge == null) return;
            float en = ((RectTransform)transform).rect.width; if (label.text == _yazi && Mathf.Approximately(en, _en)) return; _yazi = label.text; _en = en;
            float s = ((RectTransform)simge.transform).sizeDelta.x, w = Mathf.Min(label.GetPreferredValues(_yazi).x, en - s - 60f), x = -(s + 22f + w) * .5f, y = govde.Dudak * .5f;
            ((RectTransform)simge.transform).anchoredPosition = new Vector2(x + s * .5f, y);
            var l = (RectTransform)label.transform; l.sizeDelta = new Vector2(w + 6f, l.sizeDelta.y); l.anchoredPosition = new Vector2(x + s + 22f + w * .5f, y);
        }
    }

    /// <summary>
    /// Onaylanan mobil arayüzün parçaları (390 piksellik çizim → 1080 birim): açık panel, kalın düğme, fasetli simge, altıgen taş, fotoğraf, perde.
    /// Renkler ve ölçüler ArtSource/ui/mobil/kit.py ile aynıdır.
    /// </summary>
    public static class Stil
    {
        /// <summary>390 birimlik çizimden 1080 birimlik tuvale oran.</summary>
        public const float K = 1080f / 390f;
        public static readonly Color Murekkep = Theme.Hex(0x18203F), Soluk = Theme.Hex(0xC9D4EE), Gri = Theme.Hex(0x56638C), Amber = Theme.Hex(0xA35F00), Sari = Theme.Hex(0xFFDC5C), Yesil = Theme.Hex(0x5BE0A2), Gece = Theme.Hex(0x101C3E);

        // ---- simgeler ----
        static readonly string[] Adlar = { "coin", "accel", "speed", "tire", "energy", "gear", "world", "map", "pause", "play", "back", "retry", "home", "lock", "check", "flag", "sound", "music", "buzz", "next", "bulb", "lock_sari", "sound_mavi", "music_mavi", "buzz_mavi", "star", "star_bos", "calendar", "flame", "medal", "car", "eye_mavi" };
        static Texture2D _atlas;
        public static RawImage Simge(string ad, Transform p, Vector2 capa, Vector2 yer, float boy)
        {
            var r = U.Rect("Simge_" + ad, p, capa, yer, new Vector2(boy, boy)).gameObject.AddComponent<RawImage>(); r.raycastTarget = false; Degistir(r, ad); return r;
        }
        public static void Degistir(RawImage r, string ad)
        {
            if (_atlas == null) _atlas = Resources.Load<Texture2D>("UI/simgeler");
            int i = Mathf.Max(0, Array.IndexOf(Adlar, ad)); r.texture = _atlas; r.uvRect = new Rect(i % 8 / 8f, 1f - (i / 8 + 1) / 4f, 1f / 8f, 1f / 4f);
        }

        // ---- yazı ----
        static readonly Dictionary<Material, Material> _sert = new Dictionary<Material, Material>();
        /// <summary>Başlık gölgesi: yazının altında keskin lacivert kenar.</summary>
        public static TMP_Text Sert(TMP_Text t, float kay = .55f)
        {
            Theme.Apply(t, Theme.Font.Title, Theme.Style.Shadow); var m = t.fontSharedMaterial; if (m == null) return t;
            if (!_sert.TryGetValue(m, out var s) || s == null)
            {
                s = new Material(m) { name = m.name + " Sert", hideFlags = HideFlags.DontSave }; s.SetColor(ShaderUtilities.ID_UnderlayColor, Murekkep); s.SetFloat(ShaderUtilities.ID_UnderlaySoftness, 0f); s.SetFloat(ShaderUtilities.ID_UnderlayOffsetX, 0f); s.SetFloat(ShaderUtilities.ID_UnderlayOffsetY, -kay); _sert[m] = s;
            }
            t.fontSharedMaterial = s; return t;
        }
        static readonly Dictionary<Material, Material> _kenar = new Dictionary<Material, Material>();
        /// <summary>Yarış yazısı: harfin çevresinde lacivert kenar; kar ve kum üstünde de okunur.</summary>
        public static TMP_Text Kenarli(TMP_Text t)
        {
            var m = t.fontSharedMaterial; if (m == null) return t;
            if (!_kenar.TryGetValue(m, out var s) || s == null)
            {
                s = new Material(m) { name = m.name + " Kenar", hideFlags = HideFlags.DontSave }; s.EnableKeyword("UNDERLAY_ON"); s.SetColor(ShaderUtilities.ID_UnderlayColor, Murekkep);
                s.SetFloat(ShaderUtilities.ID_UnderlaySoftness, .12f); s.SetFloat(ShaderUtilities.ID_UnderlayDilate, .62f); s.SetFloat(ShaderUtilities.ID_UnderlayOffsetX, 0f); s.SetFloat(ShaderUtilities.ID_UnderlayOffsetY, -.22f); _kenar[m] = s;
            }
            t.fontSharedMaterial = s; t.UpdateMeshPadding(); return t;
        }
        public static TMP_Text Yazi(string ad, Transform p, Vector2 capa, Vector2 yer, Vector2 boy, float punto, Color c, Theme.Font f = Theme.Font.Bold, TextAlignmentOptions h = TextAlignmentOptions.Center)
        {
            var t = U.Text(ad, p, capa, yer, boy, punto, f, Theme.Style.Plain, h, c); t.enableAutoSizing = true; t.fontSizeMax = punto; t.fontSizeMin = punto * .5f; return t;
        }

        // ---- yüzeyler ----
        public static UiKalip Kalip(RectTransform rt, Ton t, float kesik = 22f, float dudak = 0f, float pah = 11f, bool dokun = false)
        {
            var k = rt.gameObject.AddComponent<UiKalip>(); k.Ton = t; k.Kesik = kesik; k.Dudak = dudak; k.Pah = pah; k.raycastTarget = dokun; return k;
        }
        public static UiKalip Panel(RectTransform rt) => Kalip(rt, Ton.Panel, 33f, 0f, 15f, true);

        public static KalipDugme Dugme(string ad, Transform p, Vector2 capa, Vector2 yer, Vector2 boy, Ton t, string yazi, string simge = null, float punto = 66f, Action tik = null, float simgeBoy = 0f)
        {
            var rt = U.Rect(ad, p, capa, yer, boy); var d = rt.gameObject.AddComponent<KalipDugme>(); bool kucuk = boy.y < 155f;
            d.govde = Kalip(rt, t, kucuk ? 22f : 33f, kucuk ? 14f : 19f, 11f, true);
            d.button = rt.gameObject.AddComponent<Button>(); d.button.targetGraphic = d.govde; d.button.transition = Selectable.Transition.None; rt.gameObject.AddComponent<PressFx>().pressed = .965f;
            if (simge != null) d.simge = Simge(simge, rt, U.Center, new Vector2(0f, d.govde.Dudak * .5f), simgeBoy > 0f ? simgeBoy : yazi == null ? boy.y * .5f : punto * 1.05f);
            if (yazi != null) { d.label = U.Text("Yazi", rt, U.Center, new Vector2(0f, d.govde.Dudak * .5f), new Vector2(boy.x - 50f, boy.y - 20f), punto, Theme.Font.Title); d.label.enableAutoSizing = simge == null; d.label.fontSizeMax = punto; d.label.fontSizeMin = punto * .55f; d.label.text = yazi; }
            d.Ton = t; if (tik != null) d.button.onClick.AddListener(() => tik()); return d;
        }

        /// <summary>Koyu etiket (bölüm no, süre); eni yazıya göre ayarlanır.</summary>
        public static TMP_Text Etiket(string ad, Transform p, Vector2 capa, Vector2 pivot, Vector2 yer, float yuk, float punto, Color c)
        {
            var rt = U.Rect(ad, p, capa, pivot, yer, new Vector2(200f, yuk)); var s = U.Shape(rt, Murekkep, Murekkep, 22f); s.Chamfer = true;
            var t = U.Text("Yazi", rt, U.Center, new Vector2(0f, 1f), new Vector2(200f, yuk), punto, Theme.Font.Bold, Theme.Style.Plain, TextAlignmentOptions.Center, c); rt.gameObject.AddComponent<EtiketEni>().yazi = t; return t;
        }

        public static TMP_Text Para(Transform p, Vector2 capa, Vector2 pivot, Vector2 yer, out RectTransform rt)
        {
            rt = U.Rect("Para", p, capa, pivot, yer, new Vector2(300f, 133f)); Kalip(rt, Ton.Koyu, 22f);
            var s = Simge("coin", rt, U.Left, new Vector2(66f, 0f), 68f); s.gameObject.AddComponent<Cevir>();
            var t = U.Text("Deger", rt, U.Left, new Vector2(112f + 85f, 1f), new Vector2(170f, 100f), 58f, Theme.Font.Heavy, Theme.Style.Plain, TextAlignmentOptions.Left); t.enableAutoSizing = true; t.fontSizeMax = 58f; t.fontSizeMin = 34f; return t;
        }

        public static UiTas Tas(string ad, Transform p, Vector2 capa, Vector2 yer, float boy, Ton t, out TMP_Text yazi, float punto = 0f)
        {
            var g = U.Rect(ad, p, capa, yer, new Vector2(boy, boy)).gameObject.AddComponent<UiTas>(); g.Ton = t; g.raycastTarget = false;
            yazi = U.Text("Yazi", g.transform, U.Center, new Vector2(-boy * .02f, boy * .01f), new Vector2(boy, boy), punto > 0f ? punto : boy * .5f, Theme.Font.Title, Theme.Style.Plain, TextAlignmentOptions.Center, UiKalip.Yazi(t)); return g;
        }

        // ---- görsel ----
        /// <summary>Alanı kaplayan resim (oranı korunur, taşan kısmı kesilir).</summary>
        public static UiFoto Foto(string ad, Transform p, string yol, float odak = .5f)
        {
            var r = U.Stretch(ad, p).gameObject.AddComponent<UiFoto>(); r.raycastTarget = false; r.Odak = odak; Resim(r, yol); return r;
        }
        /// <summary>Resmi değiştirir ve eskisini bellekten bırakır.</summary>
        public static void Resim(UiFoto r, string yol)
        {
            var eski = r.Doku; r.Doku = yol != null ? Resources.Load<Texture2D>(yol) : null; if (eski != null && eski != r.Doku) Resources.UnloadAsset(eski);
        }
        /// <summary>Üstte ve altta yazıyı okutan lacivert geçiş (yükseklikler 390'lık çizimde).</summary>
        public static void Perde(Transform p, float ust, float alt, float a = .82f)
        {
            if (ust > 0f) { var t = U.Rect("PerdeUst", p, U.Top, U.Top, Vector2.zero, new Vector2(3000f, ust * K)); U.Shape(t, Gece.WithA(a * .8f), Gece.WithA(0f), 0f).Feather = 0f; }
            if (alt > 0f) { var t = U.Rect("PerdeAlt", p, U.Bottom, U.Bottom, Vector2.zero, new Vector2(3000f, alt * K)); U.Shape(t, Gece.WithA(0f), Gece.WithA(a), 0f).Feather = 0f; }
        }
        public static void Dokunma(RectTransform rt) { var i = rt.gameObject.AddComponent<Image>(); i.color = Color.clear; }

        /// <summary>Seçilen logo: dönen disk, sıkan kaliper, yazı.</summary>
        public static RectTransform Logo(Transform p, Vector2 capa, Vector2 yer, float en, bool giris)
        {
            var kok = U.Rect("Logo", p, capa, yer, new Vector2(en, en)); float d = en * .5f; RawImage G(string ad, Vector2 y, Vector2 b) { var r = U.Rect(ad, kok, U.Center, y, b).gameObject.AddComponent<RawImage>(); r.raycastTarget = false; r.texture = Resources.Load<Texture2D>("UI/Logo/" + ad); return r; }
            var yer2 = new Vector2(0f, d * .52f); var disk = G("logo_disk", yer2, new Vector2(d, d)); var kal = G("logo_kaliper", yer2, new Vector2(d, d)); var yz = G("logo_yazi", new Vector2(0f, -en * .245f), new Vector2(en, en * 442f / 906f));
            if (giris)
            {
                Tw.Rotate(disk.transform, 1440f, 0f, 1.35f, Ease.OutCubic); var g = U.Group(kal.gameObject); Tw.Fade(g, 0f, 1f, .1f, Ease.OutQuad, .9f); Tw.Move((RectTransform)kal.transform, yer2 + new Vector2(d * .26f, d * .22f), yer2, .32f, Ease.OutBack, .9f);
                var y = U.Group(yz.gameObject); Tw.Fade(y, 0f, 1f, .12f, Ease.OutQuad, 1.05f); Tw.Scale(yz.transform, 2.2f, 1f, .34f, Ease.OutCubic, 1.05f);
            }
            return kok;
        }
    }

    /// <summary>Etiketin enini yazıya uydurur.</summary>
    public sealed class EtiketEni : MonoBehaviour
    {
        public TMP_Text yazi; public float bosluk = 78f; string _s; float _p;
        void LateUpdate() { if (yazi == null || (yazi.text == _s && yazi.fontSize == _p)) return; _s = yazi.text; _p = yazi.fontSize; float w = yazi.GetPreferredValues(_s).x; var r = (RectTransform)transform; r.sizeDelta = new Vector2(w + bosluk, r.sizeDelta.y); ((RectTransform)yazi.transform).sizeDelta = new Vector2(w + 10f, r.sizeDelta.y); }
        void OnEnable() { _s = null; LateUpdate(); }
    }

    /// <summary>Kalıp anahtar: sekizgen yuva, altıgen topuz; açıkken yeşil.</summary>
    public sealed class KalipAnahtar : MonoBehaviour
    {
        public UiKalip yuva; public UiTas topuz; public Button button; public event Action<bool> Degisti; public bool Acik { get; private set; }

        public static KalipAnahtar Kur(string ad, Transform p, Vector2 capa, Vector2 yer, Action<bool> degisti)
        {
            var rt = U.Rect(ad, p, capa, yer, new Vector2(232f, 133f)); var a = rt.gameObject.AddComponent<KalipAnahtar>(); a.yuva = Stil.Kalip(rt, Ton.Yesil, 22f, 0f, 0f, true);
            a.topuz = Stil.Tas("Topuz", rt, U.Center, Vector2.zero, 104f, Ton.Buz, out _); a.button = rt.gameObject.AddComponent<Button>(); a.button.targetGraphic = a.yuva; a.button.transition = Selectable.Transition.None; rt.gameObject.AddComponent<PressFx>().pressed = .96f;
            a.button.onClick.AddListener(() => { a.Ayarla(!a.Acik); a.Degisti?.Invoke(a.Acik); }); a.Degisti += degisti; return a;
        }
        public void Ayarla(bool acik, bool oynat = true)
        {
            Acik = acik; yuva.Ton = acik ? Ton.Yesil : Ton.Pasif; var t = (RectTransform)topuz.transform; var y = new Vector2(acik ? 53f : -53f, 0f); Tw.Kill(t); if (oynat) Tw.Move(t, t.anchoredPosition, y, .2f, Ease.OutBack); else t.anchoredPosition = y;
        }
    }

    /// <summary>Sıradaki bölümün altıgeninden yayılan halka.</summary>
    public sealed class Halka : MonoBehaviour
    {
        public float sure = 1.5f, buyuk = 1.75f; float _t; Graphic _g;
        void Awake() => _g = GetComponent<Graphic>();
        void Update() { _t += Zaman.Dt; float u = Mathf.Repeat(_t, sure) / sure, k = 1f - (1f - u) * (1f - u); transform.localScale = Vector3.one * Mathf.Lerp(1f, buyuk, k); _g.color = new Color(1f, 1f, 1f, .75f * (1f - u)); }
    }

    /// <summary>Tam ekran sayfa: açılırken yana kayarak belirir, kapanınca gizlenir; altındaki ekrana dokunuş geçirmez.</summary>
    public sealed class Sayfa : MonoBehaviour
    {
        RectTransform _kok; CanvasGroup _g; public RectTransform Kok => _kok; public RectTransform Guvenli { get; private set; } public bool Acik { get; private set; }

        public static Sayfa Kur(Transform p, string ad, int sira)
        {
            var c = U.Canvas(ad, p, sira); var s = c.gameObject.AddComponent<Sayfa>(); s._kok = U.Stretch("Sayfa", c.transform); s._g = U.Group(s._kok.gameObject); Stil.Dokunma(s._kok); s.Guvenli = U.SafeArea(c); s.Guvenli.SetParent(s._kok, false); c.gameObject.SetActive(false); return s;
        }
        public void Ac(float yan = 260f)
        {
            gameObject.SetActive(true); Acik = true; Guvenli.SetAsLastSibling(); Tw.Kill(_kok); Tw.Kill(_g); Tw.Fade(_g, 0f, 1f, .2f); Tw.Move(_kok, new Vector2(yan, 0f), Vector2.zero, .32f, Ease.OutCubic);
        }
        public void Kapat(float yan = 260f)
        {
            if (!Acik) return; Acik = false; Tw.Kill(_kok); Tw.Kill(_g); Tw.Fade(_g, 1f, 0f, .18f); Tw.Move(_kok, Vector2.zero, new Vector2(yan, 0f), .2f, Ease.InQuad).OnComplete(() => { if (this != null && !Acik) gameObject.SetActive(false); });
        }
    }

    /// <summary>Para simgesi arada bir çevrilir.</summary>
    public sealed class Cevir : MonoBehaviour
    {
        public float sure = 3.2f; float _t;
        void Update() { _t += Zaman.Dt; float u = Mathf.Repeat(_t, sure) / sure; float s = u < .7f ? 1f : Mathf.Cos((u - .7f) / .3f * 2f * Mathf.PI); transform.localScale = new Vector3(s, 1f, 1f); }
    }

    /// <summary>Ana düğme arada bir hafifçe büyür (kit.py "beat").</summary>
    public sealed class Vurus : MonoBehaviour
    {
        public float sure = 1.5f, miktar = .035f; float _t = -1.2f;
        void Update() { _t += Zaman.Dt; float u = Mathf.Repeat(Mathf.Max(0f, _t), sure) / sure, s = u < .6f ? 0f : Mathf.Sin((u - .6f) / .4f * Mathf.PI); transform.localScale = Vector3.one * (1f + miktar * s); }
    }
}
