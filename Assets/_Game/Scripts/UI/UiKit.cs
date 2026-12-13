using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace ApexBrake.UI
{
    /// <summary>Çalışma anında arayüz kurmak için küçük yardımcılar (dikey 1080×1920 referans).</summary>
    public static class UiKit
    {
        public static Canvas Canvas(string name, Transform parent = null, int order = 0)
        {
            var go = new GameObject(name, typeof(RectTransform));
            if (parent != null) go.transform.SetParent(parent, false);
            var c = go.AddComponent<Canvas>();
            c.renderMode = RenderMode.ScreenSpaceOverlay;
            c.sortingOrder = order;
            var scaler = go.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1080, 1920);
            scaler.matchWidthOrHeight = 0.5f;
            go.AddComponent<GraphicRaycaster>();
            return c;
        }

        public static void EnsureEventSystem()
        {
            if (Object.FindAnyObjectByType<UnityEngine.EventSystems.EventSystem>() != null) return;
            var es = new GameObject("EventSystem");
            es.AddComponent<UnityEngine.EventSystems.EventSystem>();
            es.AddComponent<UnityEngine.InputSystem.UI.InputSystemUIInputModule>();
        }

        public static RectTransform Rect(string name, Transform parent, Vector2 anchor, Vector2 pivot, Vector2 pos, Vector2 size)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var rt = (RectTransform)go.transform;
            rt.anchorMin = rt.anchorMax = anchor; rt.pivot = pivot;
            rt.sizeDelta = size; rt.anchoredPosition = pos;
            return rt;
        }

        public static RectTransform Stretch(string name, Transform parent)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var rt = (RectTransform)go.transform;
            rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.offsetMin = rt.offsetMax = Vector2.zero;
            return rt;
        }

        public static Image Img(RectTransform rt, Color color, bool raycast = false)
        {
            var img = rt.gameObject.AddComponent<Image>();
            img.color = color;
            img.raycastTarget = raycast;
            return img;
        }

        public static TMP_Text Text(string name, Transform parent, Vector2 anchor, Vector2 pivot, Vector2 pos, Vector2 size, float fontSize,
            TextAlignmentOptions align = TextAlignmentOptions.Center)
        {
            var rt = Rect(name, parent, anchor, pivot, pos, size);
            var t = rt.gameObject.AddComponent<TextMeshProUGUI>();
            t.fontSize = fontSize; t.alignment = align; t.color = Color.white;
            t.raycastTarget = false; t.textWrappingMode = TextWrappingModes.NoWrap; t.fontStyle = FontStyles.Bold;
            t.text = "";
            return t;
        }

        public static Button Button(string name, Transform parent, Vector2 anchor, Vector2 pivot, Vector2 pos, Vector2 size, Color color,
            out TMP_Text label, float fontSize = 72)
        {
            var rt = Rect(name, parent, anchor, pivot, pos, size);
            var img = Img(rt, color, true);
            var b = rt.gameObject.AddComponent<Button>();
            b.targetGraphic = img;
            b.onClick.AddListener(() => ApexBrake.Racing.UiSound.Play(ApexBrake.Racing.SfxSynth.Click(), 0.6f));
            label = Text("Label", rt, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, size - new Vector2(20, 10), fontSize);
            label.enableAutoSizing = true; label.fontSizeMin = 30; label.fontSizeMax = fontSize;
            return b;
        }

        /// <summary>Safe area'ya oturan tam ekran kök.</summary>
        public static RectTransform SafeArea(Canvas canvas)
        {
            var rt = Stretch("SafeArea", canvas.transform);
            var sa = Screen.safeArea;
            if (Screen.width > 0 && Screen.height > 0)
            {
                rt.anchorMin = new Vector2(sa.xMin / Screen.width, sa.yMin / Screen.height);
                rt.anchorMax = new Vector2(sa.xMax / Screen.width, sa.yMax / Screen.height);
            }
            return rt;
        }
    }
}
