using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ApexBrake.UIKit
{
    public enum BtnStyle { Primary, Success, Danger, Secondary, Dark, Ghost }

    /// <summary>Arcade düğmesi: renk geçişli eğik/yuvarlak gövde, parlama, etiket ve isteğe bağlı ikon; pasifken griye döner.</summary>
    public sealed class ArcadeButton : MonoBehaviour
    {
        public Button button;
        public UiShape body;
        public TMP_Text label, icon;
        public BtnStyle style;
        bool _inter = true;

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

        public void SetStyle(BtnStyle s) { style = s; Restyle(); }

        public void Restyle()
        {
            if (body == null) return;
            if (!_inter) { body.SetGradient(Theme.Hex(0x4A5280), Theme.Hex(0x2C3360)); body.OutlineColor = new Color(1, 1, 1, 0.08f); }
            else
            {
                U.StyleColors(style, out var top, out var bottom, out var edge);
                body.SetGradient(top, bottom); body.OutlineColor = edge;
            }
            if (label != null) label.color = _inter ? Color.white : new Color(1f, 1f, 1f, 0.55f);
            if (icon != null) icon.color = _inter ? Color.white : new Color(1f, 1f, 1f, 0.55f);
        }
    }

    /// <summary>Kaydırmalı aç/kapa anahtarı.</summary>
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
            if (animate) Tw.Move(krt, krt.anchoredPosition, new Vector2(x, 0f), 0.22f, Ease.OutBack);
            else krt.anchoredPosition = new Vector2(x, 0f);
            track.SetGradient(on ? Theme.Green : Theme.Hex(0x3A4270), on ? Theme.GreenDark : Theme.Hex(0x272D55));
        }

        public void Flip() { Set(!_on); Changed?.Invoke(_on); }
    }

    /// <summary>Çalışma anında arcade arayüzü kurmak için fabrika (dikey 1080×1920 referans).</summary>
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
            t.text = "";
            return t;
        }

        public static TMP_Text Icon(string name, Transform parent, Vector2 anchor, Vector2 pos, float size, string glyph, Color? color = null)
        {
            var t = Text(name, parent, anchor, pos, new Vector2(size * 1.2f, size * 1.2f), size, Theme.Font.Icons, Theme.Style.Plain, TextAlignmentOptions.Center, color);
            t.text = glyph;
            return t;
        }

        public static void StyleColors(BtnStyle s, out Color top, out Color bottom, out Color edge)
        {
            switch (s)
            {
                case BtnStyle.Primary: top = Theme.AccentHot; bottom = Theme.Accent; edge = new Color(1f, 0.92f, 0.6f, 0.9f); break;
                case BtnStyle.Success: top = Theme.Hex(0x3CEB95); bottom = Theme.GreenDark; edge = new Color(0.75f, 1f, 0.85f, 0.8f); break;
                case BtnStyle.Danger: top = Theme.Hex(0xFF5C78); bottom = Theme.RedDark; edge = new Color(1f, 0.75f, 0.8f, 0.8f); break;
                case BtnStyle.Secondary: top = Theme.Hex(0x5B6CFF); bottom = Theme.Hex(0x3A2FB8); edge = new Color(0.75f, 0.8f, 1f, 0.7f); break;
                case BtnStyle.Dark: top = Theme.PanelLight; bottom = Theme.Panel; edge = Theme.PanelEdge.WithA(0.8f); break;
                default: top = new Color(1f, 1f, 1f, 0.10f); bottom = new Color(1f, 1f, 1f, 0.04f); edge = new Color(1f, 1f, 1f, 0.35f); break;
            }
        }

        /// <summary>Arcade düğmesi (gölge, kenar, parlama, basma efekti). icon boş olabilir; label boş olabilir (yalnız ikon).</summary>
        public static ArcadeButton Button(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, BtnStyle style,
            string label, string icon = null, float fontSize = 64f, float skew = 0f, float radius = 28f, Action onClick = null)
        {
            var rt = Rect(name, parent, anchor, pos, size);
            var ab = rt.gameObject.AddComponent<ArcadeButton>();
            ab.style = style;
            ab.body = Shape(rt, Color.white, Color.white, radius, skew, true);
            ab.body.Outline = 4f; ab.body.Gloss = style == BtnStyle.Ghost ? 0f : 1f;
            ab.body.SetShadow(style == BtnStyle.Ghost ? 0f : 18f, new Vector2(0f, -10f), Theme.Shadow);
            ab.button = rt.gameObject.AddComponent<Button>();
            ab.button.targetGraphic = ab.body;
            ab.button.transition = Selectable.Transition.None;
            rt.gameObject.AddComponent<PressFx>();
            bool hasIcon = !string.IsNullOrEmpty(icon), hasLabel = !string.IsNullOrEmpty(label);
            if (hasIcon)
            {
                float iconSize = Mathf.Min(size.y * 0.55f, fontSize * 1.1f);
                float ix = hasLabel ? -size.x * 0.5f + iconSize * 0.5f + 36f : 0f;
                ab.icon = Icon("Icon", rt, Center, new Vector2(ix, 0f), iconSize, icon);
            }
            if (hasLabel || !hasIcon)
            {
                float lx = hasIcon ? (Mathf.Min(size.y * 0.55f, fontSize * 1.1f) * 0.5f + 10f) : 0f;
                ab.label = Text("Label", rt, Center, new Vector2(lx, 2f), size - new Vector2(40f + (hasIcon ? lx * 2f : 0f), 12f), fontSize,
                    Theme.Font.Heavy, Theme.Style.Shadow);
                ab.label.enableAutoSizing = true; ab.label.fontSizeMin = 24; ab.label.fontSizeMax = fontSize;
                ab.label.text = label ?? "";
            }
            ab.Restyle();
            if (onClick != null) ab.button.onClick.AddListener(() => onClick());
            return ab;
        }

        /// <summary>Kart/panel: koyu renk geçişi, ince açık kenar, gölge.</summary>
        public static UiShape Panel(RectTransform rt, float radius = 36f, float skew = 0f, bool raycast = false)
        {
            var s = Shape(rt, Theme.PanelLight, Theme.Panel, radius, skew, raycast);
            s.Outline = 3f; s.OutlineColor = Theme.PanelEdge.WithA(0.55f);
            s.SetShadow(28f, new Vector2(0f, -14f), Theme.Shadow);
            return s;
        }

        /// <summary>Hap (para göstergesi vb.): koyu yarı saydam zemin, solda ikon, sağda değer.</summary>
        public static TMP_Text Pill(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, string icon, Color iconColor, out RectTransform rt, float fontSize = 56f)
        {
            rt = Rect(name, parent, anchor, pos, size);
            var s = Shape(rt, Theme.Hex(0x0B0F2E, 0.75f), Theme.Hex(0x0B0F2E, 0.6f), size.y * 0.5f);
            s.Outline = 3f; s.OutlineColor = new Color(1f, 1f, 1f, 0.14f);
            var badge = Shape("Badge", rt, Left, new Vector2(size.y * 0.5f, 0f), new Vector2(size.y - 12f, size.y - 12f), Color.Lerp(iconColor, Color.white, 0.25f), iconColor * 0.8f, size.y);
            badge.rectTransform.pivot = Center;
            var ic = Icon("Icon", badge.rectTransform, Center, Vector2.zero, size.y * 0.55f, icon, Theme.Ink);
            ic.text = icon;
            var t = Text("Value", rt, Center, new Vector2(size.y * 0.35f, 2f), new Vector2(size.x - size.y - 20f, size.y), fontSize, Theme.Font.Heavy, Theme.Style.Shadow, TextAlignmentOptions.Center);
            t.enableAutoSizing = true; t.fontSizeMin = 24; t.fontSizeMax = fontSize;
            return t;
        }

        public static ToggleSwitch Toggle(string name, Transform parent, Vector2 anchor, Vector2 pos, Action<bool> changed)
        {
            var rt = Rect(name, parent, anchor, pos, new Vector2(170f, 84f));
            var ts = rt.gameObject.AddComponent<ToggleSwitch>();
            ts.track = Shape(rt, Theme.Green, Theme.GreenDark, 42f, 0f, true);
            ts.track.Outline = 3f; ts.track.OutlineColor = new Color(1f, 1f, 1f, 0.2f);
            var k = Rect("Knob", rt, Center, Vector2.zero, new Vector2(68f, 68f));
            ts.knob = Shape(k, Color.white, Theme.Hex(0xD7DCF5), 34f);
            ts.knob.SetShadow(8f, new Vector2(0f, -4f), Theme.Shadow);
            ts.button = rt.gameObject.AddComponent<Button>();
            ts.button.targetGraphic = ts.track;
            ts.button.transition = Selectable.Transition.None;
            rt.gameObject.AddComponent<PressFx>().pressed = 0.95f;
            ts.button.onClick.AddListener(ts.Flip);
            if (changed != null) ts.Changed += changed;
            return ts;
        }

        /// <summary>İlerleme çubuğu: zemin + dolgu (Fill ile).</summary>
        public static UiShape Bar(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, Color fillTop, Color fillBottom, out UiShape back)
        {
            var rt = Rect(name, parent, anchor, pos, size);
            back = Shape(rt, new Color(0f, 0f, 0.1f, 0.55f), new Color(0f, 0f, 0.1f, 0.4f), size.y * 0.5f);
            var f = Stretch("Fill", rt, 4f);
            var fill = Shape(f, fillTop, fillBottom, (size.y - 8f) * 0.5f);
            fill.Gloss = 0.8f;
            return fill;
        }

        /// <summary>Tam ekran renk geçişli zemin ve yavaş kayan çapraz hız şeritleri.</summary>
        public static RectTransform Backdrop(Transform parent, bool stripes = true)
        {
            var bg = Stretch("Backdrop", parent);
            var s = Shape(bg, Theme.BgTop, Theme.BgBottom, 0f);
            s.Feather = 0f;
            var glow = Rect("Glow", bg, new Vector2(0.5f, 0.62f), Vector2.zero, new Vector2(1500f, 1500f));
            var g = Shape(glow, Theme.Purple.WithA(0.35f), Theme.Accent.WithA(0.0f), 750f);
            g.Feather = 300f;
            if (stripes) bg.gameObject.AddComponent<SpeedStripes>();
            return bg;
        }

        public static CanvasGroup Group(GameObject go)
        {
            var g = go.GetComponent<CanvasGroup>();
            return g != null ? g : go.AddComponent<CanvasGroup>();
        }

        /// <summary>Elemanı aşağıdan kayarak ve büyüyerek getirir (sıralı giriş için delay).</summary>
        public static void PopIn(RectTransform rt, float delay = 0f, float from = 0.6f, float dy = -60f)
        {
            if (rt == null) return;
            var g = Group(rt.gameObject);
            Vector2 p = rt.anchoredPosition;
            g.alpha = 0f;
            rt.localScale = Vector3.one * from;
            Tw.Fade(g, 0f, 1f, 0.25f, Ease.OutQuad, delay);
            Tw.Scale(rt, from, 1f, 0.45f, Ease.OutBack, delay);
            Tw.Move(rt, p + new Vector2(0f, dy), p, 0.45f, Ease.OutCubic, delay);
        }
    }

    /// <summary>Zeminde yavaşça kayan, yarı saydam çapraz hız şeritleri (hareket hissi).</summary>
    public sealed class SpeedStripes : MonoBehaviour
    {
        RectTransform[] _s;
        float[] _speed;
        void Start()
        {
            var parent = (RectTransform)transform;
            _s = new RectTransform[7]; _speed = new float[7];
            for (int i = 0; i < _s.Length; i++)
            {
                var rt = U.Rect("Stripe" + i, parent, U.Center, new Vector2(UnityEngine.Random.Range(-700f, 700f), UnityEngine.Random.Range(-1100f, 1100f)),
                    new Vector2(UnityEngine.Random.Range(12f, 34f), UnityEngine.Random.Range(260f, 620f)));
                var sh = U.Shape(rt, new Color(1f, 1f, 1f, 0f), new Color(1f, 1f, 1f, UnityEngine.Random.Range(0.04f, 0.09f)), 12f);
                sh.Feather = 6f;
                rt.localRotation = Quaternion.Euler(0f, 0f, -28f);
                _s[i] = rt; _speed[i] = UnityEngine.Random.Range(140f, 320f);
                rt.SetSiblingIndex(1);
            }
        }
        void Update()
        {
            if (_s == null) return;
            var dir = new Vector2(0.4695f, -0.8829f);   // −28° eğik aşağı
            for (int i = 0; i < _s.Length; i++)
            {
                var p = _s[i].anchoredPosition + dir * _speed[i] * Time.unscaledDeltaTime;
                if (p.y < -1300f) p = new Vector2(UnityEngine.Random.Range(-900f, 500f), 1300f);
                _s[i].anchoredPosition = p;
            }
        }
    }
}
