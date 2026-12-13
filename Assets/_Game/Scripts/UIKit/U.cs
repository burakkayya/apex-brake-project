using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ApexBrake.UIKit
{
    /// <summary>Düğme türleri: Primary (tek ana eylem, sarı), Secondary (koyu yüzey), Ghost (çerçeveli saydam), Danger, Success.</summary>
    public enum BtnKind { Primary, Secondary, Ghost, Danger, Success }

    /// <summary>
    /// Tema düğmesi: pahlı (isteğe bağlı eğik) gövde, üstte ışık alan ince kenar, büyük harf etiket ve etiketle birlikte ortalanan ikon.
    /// Pasifken koyulaşır. Basma efekti PressFx'tedir.
    /// </summary>
    public sealed class UiButton : MonoBehaviour
    {
        public Button button;
        public UiShape body;
        public TMP_Text label, icon;
        public BtnKind kind;
        public float iconGap = 18f;
        bool _inter = true;
        string _laidOut;

        public bool Interactable
        {
            get => button != null && button.interactable;
            set
            {
                if (button != null) button.interactable = value;
                if (_inter == value) return;
                _inter = value;
                Restyle();
            }
        }

        public void SetKind(BtnKind k) { kind = k; Restyle(); }

        /// <summary>Boyut ya da yazı boyutu değişince ikon + etiketi yeniden ortalar.</summary>
        public void Relayout() { _laidOut = null; LateUpdate(); }

        public void Restyle()
        {
            if (body == null) return;
            Color fg;
            if (!_inter)
            {
                body.SetGradient(Theme.Hex(0x262D3B), Theme.Hex(0x1D222D));
                body.SetOutline(2f, Theme.Stroke, Theme.Stroke);
                fg = Theme.Text3;
            }
            else
            {
                U.KindColors(kind, out var top, out var bottom, out var edgeTop, out var edgeBottom, out fg);
                body.SetGradient(top, bottom);
                body.SetOutline(2f, edgeTop, edgeBottom);
            }
            if (label != null) label.color = fg;
            if (icon != null) icon.color = fg;
        }

        void LateUpdate()
        {
            // ikon + etiket birlikte ortalanır (etiket değişince yeniden yerleşir)
            if (icon == null || label == null || label.text == _laidOut) return;
            _laidOut = label.text;
            var rt = (RectTransform)transform;
            float avail = rt.rect.width - 80f;
            float iw = icon.fontSize;
            float tw = string.IsNullOrEmpty(label.text) ? 0f : Mathf.Min(label.GetPreferredValues(label.text).x, avail - iw - iconGap);
            float total = tw > 0f ? iw + iconGap + tw : iw;
            float x0 = -total * 0.5f;
            ((RectTransform)icon.transform).anchoredPosition = new Vector2(x0 + iw * 0.5f, 0f);
            var lrt = (RectTransform)label.transform;
            lrt.sizeDelta = new Vector2(Mathf.Max(10f, tw + 4f), lrt.sizeDelta.y);
            lrt.anchoredPosition = new Vector2(x0 + iw + iconGap + tw * 0.5f, lrt.anchoredPosition.y);
        }
    }

    /// <summary>Kaydırmalı aç/kapa anahtarı (açıkken vurgu renginde).</summary>
    public sealed class ToggleSwitch : MonoBehaviour
    {
        public UiShape track, knob;
        public Button button;
        public event Action<bool> Changed;
        bool _on;
        public bool On => _on;

        public void Set(bool on, bool animate = true)
        {
            _on = on;
            var krt = (RectTransform)knob.transform;
            float w = ((RectTransform)track.transform).rect.width, kw = krt.rect.width;
            float x = on ? w * 0.5f - kw * 0.5f - 8f : -w * 0.5f + kw * 0.5f + 8f;
            if (animate) Tw.Move(krt, krt.anchoredPosition, new Vector2(x, 0f), 0.18f, Ease.OutCubic);
            else krt.anchoredPosition = new Vector2(x, 0f);
            track.SetGradient(on ? Theme.AccentHi : Theme.Hex(0x2A3242), on ? Theme.Accent : Theme.Hex(0x222938));
            track.SetOutline(2f, on ? new Color(1f, 1f, 1f, 0.45f) : Theme.StrokeHi, on ? Theme.AccentDeep.WithA(0.6f) : Theme.Stroke);
            knob.SetGradient(on ? Color.white : Theme.Hex(0xC9D0DC), on ? Theme.Hex(0xF1F1F1) : Theme.Hex(0xA9B2C4));
        }

        public void Flip() { Set(!_on); Changed?.Invoke(_on); }
    }

    /// <summary>Bölümlü seçici (ör. dil TR | EN): seçili bölüm vurgu renginde, gösterge kayar.</summary>
    public sealed class SegmentedControl : MonoBehaviour
    {
        public UiShape thumb;
        public TMP_Text[] labels;
        public event Action<int> Changed;
        int _index = -1;
        public int Index => _index;

        public void Set(int i, bool animate = true)
        {
            if (labels == null || labels.Length == 0) return;
            i = Mathf.Clamp(i, 0, labels.Length - 1);
            var rt = (RectTransform)transform;
            float w = rt.rect.width / labels.Length;
            var trt = (RectTransform)thumb.transform;
            var to = new Vector2(-rt.rect.width * 0.5f + w * (i + 0.5f), 0f);
            if (animate && _index >= 0) Tw.Move(trt, trt.anchoredPosition, to, 0.2f, Ease.OutCubic); else trt.anchoredPosition = to;
            for (int k = 0; k < labels.Length; k++) labels[k].color = k == i ? Theme.Ink : Theme.Text2;
            _index = i;
        }

        public void Pick(int i) { if (i == _index) return; Set(i); UiFeedback.Tap(); Changed?.Invoke(i); }
    }

    /// <summary>Çalışma anında tema arayüzü kurmak için fabrika (dikey 1080×1920 referans).</summary>
    public static class U
    {
        public static readonly Vector2 Center = new Vector2(0.5f, 0.5f), Top = new Vector2(0.5f, 1f), Bottom = new Vector2(0.5f, 0f),
            TopLeft = new Vector2(0f, 1f), TopRight = new Vector2(1f, 1f), BottomLeft = Vector2.zero, BottomRight = new Vector2(1f, 0f),
            Left = new Vector2(0f, 0.5f), Right = new Vector2(1f, 0.5f);

        public static Canvas Canvas(string name, Transform parent = null, int order = 0)
        {
            var go = new GameObject(name, typeof(RectTransform));
            if (parent != null) go.transform.SetParent(parent, false);
            var c = go.AddComponent<Canvas>();
            c.renderMode = RenderMode.ScreenSpaceOverlay;
            // başka bir tuvalin içindeyse: sıra numarası ancak sıralama geçersiz kılınınca işler (ör. ödül paneli göstergenin üstünde)
            // ve iç içe tuval kendiliğinden ekranı kaplamaz (varsayılan 100×100, ortada): ebeveynini tam kaplasın.
            if (parent != null && parent.GetComponentInParent<Canvas>() != null)
            {
                c.overrideSorting = true;
                var rt = (RectTransform)go.transform;
                rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.offsetMin = rt.offsetMax = Vector2.zero;
            }
            c.sortingOrder = order;
            var scaler = go.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1080, 1920);
            scaler.matchWidthOrHeight = 0.5f;
            go.AddComponent<GraphicRaycaster>();
            return c;
        }

        /// <summary>Kameranın uzak düzlemine yakın, 3D sahnenin arkasında duran zemin tuvali (garajdaki araç önünde görünür).</summary>
        public static Canvas BackdropCanvas(string name, Camera cam, float distance)
        {
            var go = new GameObject(name, typeof(RectTransform));
            var c = go.AddComponent<Canvas>();
            c.renderMode = RenderMode.ScreenSpaceCamera;
            c.worldCamera = cam;
            c.planeDistance = distance;
            var scaler = go.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1080, 1920);
            scaler.matchWidthOrHeight = 0.5f;
            return c;
        }

        public static RectTransform SafeArea(Canvas canvas)
        {
            var rt = Stretch("SafeArea", canvas.transform);
            if (canvas.transform.parent != null && canvas.transform.parent.GetComponentInParent<Canvas>() != null) return rt;   // iç içe tuval: ebeveyn zaten güvenli alanda
            var sa = Screen.safeArea;
            if (Screen.width > 0 && Screen.height > 0)
            {
                rt.anchorMin = new Vector2(sa.xMin / Screen.width, sa.yMin / Screen.height);
                rt.anchorMax = new Vector2(sa.xMax / Screen.width, sa.yMax / Screen.height);
            }
            return rt;
        }

        /// <summary>Çapaya göre merkezi pos'ta duran dikdörtgen (pivot ortada).</summary>
        public static RectTransform Rect(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size) =>
            Rect(name, parent, anchor, Center, pos, size);

        public static RectTransform Rect(string name, Transform parent, Vector2 anchor, Vector2 pivot, Vector2 pos, Vector2 size)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var rt = (RectTransform)go.transform;
            rt.anchorMin = rt.anchorMax = anchor; rt.pivot = pivot;
            rt.sizeDelta = size; rt.anchoredPosition = pos;
            return rt;
        }

        public static RectTransform Stretch(string name, Transform parent, float inset = 0f)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var rt = (RectTransform)go.transform;
            rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one;
            rt.offsetMin = new Vector2(inset, inset); rt.offsetMax = new Vector2(-inset, -inset);
            return rt;
        }

        /// <summary>Yatayda ebeveyni kaplayan (kenarlardan inset), sabit yükseklikli şerit; y, anchorY çapasına göre.</summary>
        public static RectTransform Row(string name, Transform parent, float anchorY, float y, float height, float inset = Theme.Gutter)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var rt = (RectTransform)go.transform;
            rt.anchorMin = new Vector2(0f, anchorY); rt.anchorMax = new Vector2(1f, anchorY); rt.pivot = Center;
            rt.sizeDelta = new Vector2(-inset * 2f, height); rt.anchoredPosition = new Vector2(0f, y);
            return rt;
        }

        public static UiShape Shape(RectTransform rt, Color top, Color bottom, float radius = 24f, float skew = 0f, bool raycast = false)
        {
            var s = rt.gameObject.AddComponent<UiShape>();
            s.SetGradient(top, bottom);
            s.Radius = radius; s.Skew = skew;
            s.raycastTarget = raycast;
            return s;
        }

        public static UiShape Shape(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, Color top, Color bottom, float radius = 24f, float skew = 0f) =>
            Shape(Rect(name, parent, anchor, pos, size), top, bottom, radius, skew);

        public static TMP_Text Text(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, float fontSize,
            Theme.Font font = Theme.Font.Bold, Theme.Style style = Theme.Style.Plain, TextAlignmentOptions align = TextAlignmentOptions.Center, Color? color = null)
        {
            var rt = Rect(name, parent, anchor, pos, size);
            var t = rt.gameObject.AddComponent<TextMeshProUGUI>();
            Theme.Apply(t, font, style);
            t.fontSize = fontSize; t.alignment = align; t.color = color ?? Color.white;
            t.raycastTarget = false; t.textWrappingMode = TextWrappingModes.NoWrap;
            t.overflowMode = TextOverflowModes.Overflow;
            t.text = "";
            return t;
        }

        /// <summary>Etiket: düz ekstra kalın, aralıklı büyük harf, ikincil renk.</summary>
        public static TMP_Text Caption(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, string text, float fontSize = 28f,
            TextAlignmentOptions align = TextAlignmentOptions.Center, Color? color = null, float spacing = 10f)
        {
            var t = Text(name, parent, anchor, pos, size, fontSize, Theme.Font.Bold, Theme.Style.Plain, align, color ?? Theme.Text2);
            Theme.Caps(t, spacing);
            t.text = text ?? "";
            return t;
        }

        public static TMP_Text Icon(string name, Transform parent, Vector2 anchor, Vector2 pos, float size, string glyph, Color? color = null)
        {
            var t = Text(name, parent, anchor, pos, new Vector2(size * 1.2f, size * 1.2f), size, Theme.Font.Icons, Theme.Style.Plain, TextAlignmentOptions.Center, color);
            t.text = glyph;
            return t;
        }

        public static void KindColors(BtnKind k, out Color top, out Color bottom, out Color edgeTop, out Color edgeBottom, out Color fg)
        {
            switch (k)
            {
                case BtnKind.Primary:
                    top = Theme.AccentHi; bottom = Theme.Accent; edgeTop = new Color(1f, 1f, 1f, 0.65f); edgeBottom = Theme.AccentDeep; fg = Theme.Ink; break;
                case BtnKind.Danger:
                    top = Theme.Hex(0xFF5A5E); bottom = Theme.Red; edgeTop = new Color(1f, 1f, 1f, 0.45f); edgeBottom = Theme.RedDeep; fg = Color.white; break;
                case BtnKind.Success:
                    top = Theme.Hex(0x5CF0A8); bottom = Theme.Green; edgeTop = new Color(1f, 1f, 1f, 0.5f); edgeBottom = Theme.GreenDeep; fg = Theme.Ink; break;
                case BtnKind.Ghost:
                    top = new Color(1f, 1f, 1f, 0.06f); bottom = new Color(1f, 1f, 1f, 0.03f); edgeTop = new Color(1f, 1f, 1f, 0.26f); edgeBottom = new Color(1f, 1f, 1f, 0.12f); fg = Color.white; break;
                default:
                    top = Theme.SurfaceHi; bottom = Theme.Surface2; edgeTop = Theme.StrokeHi; edgeBottom = Theme.Stroke; fg = Color.white; break;
            }
        }

        /// <summary>
        /// Tema düğmesi. icon ya da label boş olabilir. skew: true ise yüksekliğe oranla eğik (ana eylemler). Etiket büyük harf,
        /// eğik ekstra kalın; ikon etiketle birlikte ortalanır.
        /// </summary>
        public static UiButton Button(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, BtnKind kind,
            string label, string icon = null, float fontSize = 48f, bool skew = false, Action onClick = null)
        {
            var rt = Rect(name, parent, anchor, pos, size);
            var b = rt.gameObject.AddComponent<UiButton>();
            b.kind = kind;
            b.body = Shape(rt, Color.white, Color.white, Mathf.Min(Theme.Radius, size.y * 0.22f), skew ? size.y * Theme.ButtonSkew : 0f, true);
            b.body.Chamfer = true;
            if (kind == BtnKind.Primary || kind == BtnKind.Danger || kind == BtnKind.Success)
                b.body.SetShadow(26f, new Vector2(0f, -8f), new Color(0f, 0f, 0f, 0.45f));
            else if (kind == BtnKind.Secondary) b.body.SetShadow(18f, new Vector2(0f, -6f), new Color(0f, 0f, 0f, 0.35f));
            b.button = rt.gameObject.AddComponent<Button>();
            b.button.targetGraphic = b.body;
            b.button.transition = Selectable.Transition.None;
            rt.gameObject.AddComponent<PressFx>();
            bool hasIcon = !string.IsNullOrEmpty(icon), hasLabel = !string.IsNullOrEmpty(label);
            if (hasIcon)
            {
                float iconSize = hasLabel ? Mathf.Min(size.y * 0.42f, fontSize * 1.05f) : Mathf.Min(size.x, size.y) * 0.5f;
                b.icon = Icon("Icon", rt, Center, Vector2.zero, iconSize, icon);
            }
            if (hasLabel)
            {
                b.label = Text("Label", rt, Center, new Vector2(0f, 1f), new Vector2(size.x - 60f, size.y - 8f), fontSize, Theme.Font.Heavy, Theme.Style.Plain);
                Theme.Caps(b.label, 3f);
                b.label.text = label;
            }
            b.Restyle();
            if (onClick != null) b.button.onClick.AddListener(() => onClick());
            return b;
        }

        /// <summary>Yalnız ikonlu kare düğme (ayarlar, duraklat, geri).</summary>
        public static UiButton IconButton(string name, Transform parent, Vector2 anchor, Vector2 pos, float size, string icon, Action onClick, BtnKind kind = BtnKind.Ghost) =>
            Button(name, parent, anchor, pos, new Vector2(size, size), kind, null, icon, size * 0.5f, false, onClick);

        /// <summary>Kart: koyu yüzey, pahlı köşe, üstte ışık alan ince kenar ve gölge.</summary>
        public static UiShape Card(RectTransform rt, float radius = Theme.Radius + 4f, bool raycast = false, bool shadow = true)
        {
            var s = Shape(rt, Theme.Surface2, Theme.Surface, radius, 0f, raycast);
            s.Chamfer = true;
            s.SetOutline(2f, Theme.StrokeHi, Theme.Stroke);
            if (shadow) s.SetShadow(30f, new Vector2(0f, -10f), new Color(0f, 0f, 0f, 0.35f));
            return s;
        }

        /// <summary>Oyun görüntüsü üstünde yarı saydam cam plaka (yarış göstergesi).</summary>
        public static UiShape Glass(RectTransform rt, float radius = Theme.Radius, float skew = 0f)
        {
            var s = Shape(rt, Theme.GlassHi, Theme.Glass, radius, skew);
            s.Chamfer = true;
            s.SetOutline(2f, new Color(1f, 1f, 1f, 0.16f), new Color(1f, 1f, 1f, 0.04f));
            return s;
        }

        /// <summary>İnce ayraç çizgisi.</summary>
        public static UiShape Divider(Transform parent, Vector2 anchor, Vector2 pos, float width)
        {
            var s = Shape("Divider", parent, anchor, pos, new Vector2(width, 2f), Theme.Stroke, Theme.Stroke, 0f);
            s.Feather = 0.5f;
            return s;
        }

        /// <summary>Küçük etiket hapı: isteğe bağlı ikon + metin.</summary>
        public static TMP_Text Chip(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, string icon, Color iconColor, out UiShape body, float fontSize = 30f)
        {
            var rt = Rect(name, parent, anchor, pos, size);
            body = Shape(rt, Theme.Hex(0x0A0E16, 0.8f), Theme.Hex(0x0A0E16, 0.68f), size.y * 0.5f);
            body.SetOutline(2f, new Color(1f, 1f, 1f, 0.16f), new Color(1f, 1f, 1f, 0.06f));
            bool hasIcon = !string.IsNullOrEmpty(icon);
            if (hasIcon) Icon("Icon", rt, Left, new Vector2(size.y * 0.55f, 0f), size.y * 0.52f, icon, iconColor);
            var t = Text("Text", rt, Center, new Vector2(hasIcon ? size.y * 0.3f : 0f, 1f), new Vector2(size.x - (hasIcon ? size.y * 1.1f : 30f), size.y), fontSize, Theme.Font.Bold);
            Theme.Caps(t, 4f);
            t.enableAutoSizing = true; t.fontSizeMin = fontSize * 0.6f; t.fontSizeMax = fontSize;
            return t;
        }

        /// <summary>Para göstergesi: koyu hap, solda altın para, sağda değer.</summary>
        public static TMP_Text Currency(string name, Transform parent, Vector2 anchor, Vector2 pivot, Vector2 pos, Vector2 size, out RectTransform rt)
        {
            rt = Rect(name, parent, anchor, pivot, pos, size);
            var s = Shape(rt, Theme.Hex(0x0C111B, 0.86f), Theme.Hex(0x0C111B, 0.72f), size.y * 0.5f);
            s.SetOutline(2f, new Color(1f, 1f, 1f, 0.16f), new Color(1f, 1f, 1f, 0.05f));
            var coin = Rect("Coin", rt, Left, new Vector2(size.y * 0.5f, 0f), new Vector2(size.y - 20f, size.y - 20f));
            var cs = Shape(coin, Theme.Hex(0xFFDC6B), Theme.Hex(0xE8A317), size.y);
            cs.SetOutline(2f, new Color(1f, 1f, 1f, 0.6f), Theme.Hex(0xB8780A));
            Icon("Icon", coin, Center, Vector2.zero, size.y * 0.46f, Theme.IcCoin, Theme.Hex(0x5A3A00));
            float w = size.x - size.y - 30f;
            var t = Text("Value", rt, Left, new Vector2(size.y + 8f + w * 0.5f, 1f), new Vector2(w, size.y), size.y * 0.5f,
                Theme.Font.Title, Theme.Style.Plain, TextAlignmentOptions.Left);
            return t;
        }

        public static ToggleSwitch Toggle(string name, Transform parent, Vector2 anchor, Vector2 pos, Action<bool> changed)
        {
            var rt = Rect(name, parent, anchor, pos, new Vector2(136f, 72f));
            var ts = rt.gameObject.AddComponent<ToggleSwitch>();
            ts.track = Shape(rt, Theme.Accent, Theme.AccentDeep, 36f, 0f, true);
            var k = Rect("Knob", rt, Center, Vector2.zero, new Vector2(56f, 56f));
            ts.knob = Shape(k, Color.white, Theme.Hex(0xE6E9EF), 28f);
            ts.knob.SetShadow(8f, new Vector2(0f, -3f), new Color(0f, 0f, 0f, 0.35f));
            ts.button = rt.gameObject.AddComponent<Button>();
            ts.button.targetGraphic = ts.track;
            ts.button.transition = Selectable.Transition.None;
            rt.gameObject.AddComponent<PressFx>().pressed = 0.96f;
            ts.button.onClick.AddListener(ts.Flip);
            if (changed != null) ts.Changed += changed;
            return ts;
        }

        public static SegmentedControl Segmented(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, string[] options, Action<int> changed)
        {
            var rt = Rect(name, parent, anchor, pos, size);
            var bg = Shape(rt, Theme.Hex(0x0A0E16, 0.9f), Theme.Hex(0x0A0E16, 0.8f), 12f);
            bg.Chamfer = true; bg.SetOutline(2f, Theme.Stroke, Theme.Stroke);
            var sc = rt.gameObject.AddComponent<SegmentedControl>();
            float w = size.x / options.Length;
            var th = Rect("Thumb", rt, Center, Vector2.zero, new Vector2(w - 10f, size.y - 10f));
            sc.thumb = Shape(th, Theme.AccentHi, Theme.Accent, 9f);
            sc.thumb.Chamfer = true;
            sc.labels = new TMP_Text[options.Length];
            for (int i = 0; i < options.Length; i++)
            {
                int idx = i;
                var cell = Rect("Opt" + i, rt, Center, new Vector2(-size.x * 0.5f + w * (i + 0.5f), 0f), new Vector2(w, size.y));
                var hit = cell.gameObject.AddComponent<Image>(); hit.color = new Color(0f, 0f, 0f, 0f);
                cell.gameObject.AddComponent<Button>().onClick.AddListener(() => sc.Pick(idx));
                sc.labels[i] = Text("Label", cell, Center, new Vector2(0f, 1f), new Vector2(w - 10f, size.y), size.y * 0.42f, Theme.Font.Heavy);
                Theme.Caps(sc.labels[i], 3f);
                sc.labels[i].text = options[i];
            }
            if (changed != null) sc.Changed += changed;
            return sc;
        }

        /// <summary>İlerleme çubuğu: zemin + dolgu (Fill ile).</summary>
        public static UiShape Bar(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, Color fillTop, Color fillBottom, out UiShape back)
        {
            var rt = Rect(name, parent, anchor, pos, size);
            back = Shape(rt, new Color(1f, 1f, 1f, 0.08f), new Color(1f, 1f, 1f, 0.05f), size.y * 0.5f);
            var f = Stretch("Fill", rt);
            var fill = Shape(f, fillTop, fillBottom, size.y * 0.5f);
            return fill;
        }

        /// <summary>
        /// Menü zemini: koyu dikey geçiş, ortada soğuk bir ışık havuzu, altta hafif vurgu ışığı ve kenar karartması (vinyet).
        /// </summary>
        public static RectTransform Backdrop(Transform parent)
        {
            var bg = Stretch("Backdrop", parent);
            var s = Shape(bg, Theme.Hex(0x141B29), Theme.Bg0, 0f);
            s.Feather = 0f;
            var glow = Rect("Glow", bg, new Vector2(0.5f, 0.6f), Vector2.zero, new Vector2(1300f, 1100f));
            var g = Shape(glow, Theme.Hex(0x3A5578, 0.30f), Theme.Hex(0x3A5578, 0.30f), 550f);
            g.Feather = 420f;
            var warm = Rect("Warm", bg, new Vector2(0.5f, 0.0f), Vector2.zero, new Vector2(1400f, 500f));
            var w = Shape(warm, Theme.Accent.WithA(0.035f), Theme.Accent.WithA(0.035f), 250f);
            w.Feather = 260f;
            Vignette(bg, 0.55f);
            return bg;
        }

        /// <summary>Dört kenarda içe doğru solan koyu şeritler.</summary>
        public static void Vignette(RectTransform parent, float strength)
        {
            var c = new Color(0f, 0f, 0f, strength);
            var top = Rect("VigTop", parent, Top, Top, Vector2.zero, new Vector2(3000f, 420f));
            Shape(top, c, c.WithA(0f), 0f).Feather = 0f;
            var bot = Rect("VigBottom", parent, Bottom, Bottom, Vector2.zero, new Vector2(3000f, 420f));
            Shape(bot, c.WithA(0f), c, 0f).Feather = 0f;
            var left = Rect("VigLeft", parent, Left, Left, Vector2.zero, new Vector2(260f, 4000f));
            var ls = Shape(left, c, c.WithA(0f), 0f); ls.Horizontal = true; ls.Feather = 0f;
            var right = Rect("VigRight", parent, Right, Right, Vector2.zero, new Vector2(260f, 4000f));
            var rs = Shape(right, c.WithA(0f), c, 0f); rs.Horizontal = true; rs.Feather = 0f;
        }

        public static CanvasGroup Group(GameObject go)
        {
            var g = go.GetComponent<CanvasGroup>();
            return g != null ? g : go.AddComponent<CanvasGroup>();
        }

        /// <summary>Elemanı hafifçe kayarak ve belirerek getirir (sıralı giriş için delay).</summary>
        public static void PopIn(RectTransform rt, float delay = 0f, float from = 0.96f, float dy = -28f)
        {
            if (rt == null) return;
            var g = Group(rt.gameObject);
            Vector2 p = rt.anchoredPosition;
            g.alpha = 0f;
            rt.localScale = Vector3.one * from;
            Tw.Fade(g, 0f, 1f, 0.28f, Ease.OutQuad, delay);
            Tw.Scale(rt, from, 1f, 0.36f, Ease.OutCubic, delay);
            Tw.Move(rt, p + new Vector2(0f, dy), p, 0.36f, Ease.OutCubic, delay);
        }

        /// <summary>Yandan kayarak gelir.</summary>
        public static void SlideIn(RectTransform rt, float delay, float dx)
        {
            if (rt == null) return;
            var g = Group(rt.gameObject);
            Vector2 p = rt.anchoredPosition;
            g.alpha = 0f;
            Tw.Fade(g, 0f, 1f, 0.22f, Ease.OutQuad, delay);
            Tw.Move(rt, p + new Vector2(dx, 0f), p, 0.38f, Ease.OutCubic, delay);
        }
    }
}
