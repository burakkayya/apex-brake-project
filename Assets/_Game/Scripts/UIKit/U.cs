using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ApexBrake.UIKit
{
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
            scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand;   // telefonda en 1080, tablette boy 1920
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
            scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand;   // telefonda en 1080, tablette boy 1920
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
            t.overflowMode = TextOverflowModes.Overflow;
            t.text = "";
            return t;
        }

        public static TMP_Text Icon(string name, Transform parent, Vector2 anchor, Vector2 pos, float size, string glyph, Color? color = null)
        {
            var t = Text(name, parent, anchor, pos, new Vector2(size * 1.2f, size * 1.2f), size, Theme.Font.Icons, Theme.Style.Plain, TextAlignmentOptions.Center, color);
            t.text = glyph;
            return t;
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
