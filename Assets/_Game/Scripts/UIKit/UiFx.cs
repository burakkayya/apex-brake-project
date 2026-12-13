using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ApexBrake.UIKit
{
    /// <summary>Arayüz geri bildirim kancaları (ses ve titreşim oyun katmanında bağlanır; UIKit oyuna bağımlı değildir).</summary>
    public static class UiFeedback
    {
        public static Action Press;          // düğmeye basıldı (tık sesi)
        public static Action<float> Haptic;  // titreşim (0..1 güç)
        public static void Tap() { Press?.Invoke(); Haptic?.Invoke(0.2f); }
    }

    /// <summary>Basınca hafifçe ezilir ve kararır, bırakınca yumuşakça geri gelir. Pasif düğmede küçük bir sallanma.</summary>
    public sealed class PressFx : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler
    {
        public float pressed = 0.95f;
        public bool sound = true;
        Selectable _sel;
        Graphic _g;
        bool _down;
        Vector3 _base = Vector3.one;

        void Awake()
        {
            _sel = GetComponent<Selectable>();
            _g = GetComponent<Graphic>();
            _base = transform.localScale == Vector3.zero ? Vector3.one : transform.localScale;
        }

        bool Interactable => _sel == null || (_sel.interactable && _sel.isActiveAndEnabled);

        public void OnPointerDown(PointerEventData e)
        {
            _down = true;
            if (!Interactable) { Tw.Shake((RectTransform)transform, 8f, 0.25f); return; }
            Tw.Kill(transform, "press");
            Tw.Scale(transform, transform.localScale, _base * pressed, 0.07f, Ease.OutQuad).SetTag("press");
            if (_g != null) _g.color = new Color(0.86f, 0.86f, 0.86f, 1f);
            if (sound) UiFeedback.Tap();
        }

        public void OnPointerUp(PointerEventData e) => Release();
        public void OnPointerExit(PointerEventData e) { if (_down) Release(); }

        void Release()
        {
            if (!_down) return;
            _down = false;
            Tw.Kill(transform, "press");
            Tw.Scale(transform, transform.localScale, _base, 0.22f, Ease.OutBack).SetTag("press");
            if (_g != null) _g.color = Color.white;
        }

        void OnDisable() { _down = false; transform.localScale = _base; if (_g != null) _g.color = Color.white; }
    }

    /// <summary>Hafif nefes alma (dikkat çekmesi gereken öğe). PressFx ile çakışmasın diye sarmalayıcıya konur.</summary>
    public sealed class Pulse : MonoBehaviour
    {
        public float amount = 0.03f, period = 1.6f;
        float _t;
        void Update()
        {
            _t += Time.unscaledDeltaTime;
            float s = 1f + amount * (0.5f + 0.5f * Mathf.Sin(_t * 2f * Mathf.PI / period));
            transform.localScale = new Vector3(s, s, 1f);
        }
        void OnDisable() => transform.localScale = Vector3.one;
    }

    /// <summary>Saydamlığı yavaşça dalgalanır (seçili/sıradaki öğe vurgusu).</summary>
    public sealed class Breathe : MonoBehaviour
    {
        public float min = 0.35f, max = 1f, period = 1.8f;
        CanvasGroup _g; float _t;
        void Awake() => _g = U.Group(gameObject);
        void Update()
        {
            _t += Time.unscaledDeltaTime;
            _g.alpha = Mathf.Lerp(min, max, 0.5f + 0.5f * Mathf.Sin(_t * 2f * Mathf.PI / period));
        }
    }

    /// <summary>Düğmenin üstünden periyodik geçen çapraz parıltı şeridi (maske içinde).</summary>
    public sealed class Shine : MonoBehaviour
    {
        public RectTransform band;
        public float period = 3.4f, sweep = 0.6f;
        float _t;
        void Update()
        {
            if (band == null) return;
            _t += Time.unscaledDeltaTime;
            float w = ((RectTransform)transform).rect.width + band.rect.width * 2f;
            float u = Mathf.Repeat(_t, period) / sweep;
            band.gameObject.SetActive(u <= 1f);
            if (u <= 1f) band.anchoredPosition = new Vector2(-w * 0.5f + w * Tw.Evaluate(Ease.InOutSine, u), 0f);
        }

        /// <summary>Hedefin üstüne maske içinde parıltı şeridi ekler (etiket ve ikon üstte kalır).</summary>
        public static void Add(RectTransform target, float alpha = 0.28f, params Component[] keepOnTop)
        {
            var mask = U.Stretch("ShineMask", target, 3f);
            mask.gameObject.AddComponent<RectMask2D>();
            var band = U.Rect("Band", mask, U.Center, Vector2.zero, new Vector2(90f, 600f));
            var bs = U.Shape(band, new Color(1f, 1f, 1f, alpha), new Color(1f, 1f, 1f, alpha), 0f);
            bs.Feather = 34f;
            band.localRotation = Quaternion.Euler(0f, 0f, -24f);
            mask.gameObject.AddComponent<Shine>().band = band;
            foreach (var c in keepOnTop) if (c != null) c.transform.SetAsLastSibling();
        }
    }

    /// <summary>Sürekli döndürür (ödül ışığı, yükleniyor).</summary>
    public sealed class Spin : MonoBehaviour
    {
        public float degPerSec = 25f;
        void Update() => transform.Rotate(0f, 0f, -degPerSec * Time.unscaledDeltaTime);
    }

    /// <summary>Yavaşça aşağı yukarı süzülür.</summary>
    public sealed class Floaty : MonoBehaviour
    {
        public float amp = 10f, period = 2.2f, phase;
        Vector2 _base; bool _init;
        void OnEnable() { _init = false; }
        void Update()
        {
            var rt = (RectTransform)transform;
            if (!_init) { _base = rt.anchoredPosition; _init = true; }
            phase += Time.unscaledDeltaTime * 2f * Mathf.PI / period;
            rt.anchoredPosition = _base + new Vector2(0f, Mathf.Sin(phase) * amp);
        }
    }

    /// <summary>
    /// Açılır pencere: tam ekran karartma + ortada kart. Açılırken karartma belirir, kart hafifçe büyüyüp belirir (0.25 sn);
    /// kapanırken tersi. Karartmaya dokunmak isteğe bağlı kapatır.
    /// </summary>
    public sealed class UiModal : MonoBehaviour
    {
        public RectTransform card;
        public CanvasGroup dim, cardGroup;
        public bool IsOpen { get; private set; }
        public event Action Closed;

        public static UiModal Create(Transform parent, string name, int order, Vector2 cardSize, bool closeOnDim, float dimAlpha = 0.78f)
        {
            var canvas = U.Canvas(name, parent, order);
            var m = canvas.gameObject.AddComponent<UiModal>();
            var dimRt = U.Stretch("Dim", canvas.transform);
            var ds = U.Shape(dimRt, new Color(0.01f, 0.015f, 0.03f, dimAlpha * 0.85f), new Color(0.01f, 0.015f, 0.03f, dimAlpha), 0f, 0f, true);
            ds.Feather = 0f;
            if (closeOnDim) dimRt.gameObject.AddComponent<Button>().onClick.AddListener(m.Close);
            m.dim = U.Group(dimRt.gameObject);
            var safe = U.SafeArea(canvas);
            m.card = U.Rect("Card", safe, U.Center, Vector2.zero, cardSize);
            var cs = U.Card(m.card, Theme.Radius + 8f, true);
            cs.SetGradient(Theme.Hex(0x1B2232), Theme.Hex(0x121826));
            m.cardGroup = U.Group(m.card.gameObject);
            canvas.gameObject.SetActive(false);
            return m;
        }

        public void Open()
        {
            gameObject.SetActive(true);
            IsOpen = true;
            Tw.Kill(dim); Tw.Kill(card); Tw.Kill(cardGroup);
            Tw.Fade(dim, 0f, 1f, 0.2f);
            Tw.Fade(cardGroup, 0f, 1f, 0.2f);
            Tw.Scale(card, 0.94f, 1f, 0.3f, Ease.OutCubic);
            Tw.Move(card, new Vector2(0f, -24f), Vector2.zero, 0.3f, Ease.OutCubic);
        }

        public void Close()
        {
            if (!IsOpen) return;
            IsOpen = false;
            Tw.Kill(dim); Tw.Kill(card); Tw.Kill(cardGroup);
            Tw.Fade(dim, dim.alpha, 0f, 0.16f);
            Tw.Fade(cardGroup, cardGroup.alpha, 0f, 0.14f);
            Tw.Scale(card, 1f, 0.96f, 0.16f, Ease.InQuad).OnComplete(() => { if (this != null && !IsOpen) gameObject.SetActive(false); });
            Closed?.Invoke();
        }
    }

    /// <summary>Sahne açılışlarında siyahtan yumuşak geçiş (yüklemeyi geciktirmez; dokunuşları engellemez).</summary>
    public sealed class SceneFade : MonoBehaviour
    {
        static SceneFade _i;
        CanvasGroup _g;

        public static void Install()
        {
            if (_i != null) return;
            var canvas = U.Canvas("[SceneFade]", null, 1000);
            DontDestroyOnLoad(canvas.gameObject);
            _i = canvas.gameObject.AddComponent<SceneFade>();
            var rt = U.Stretch("Black", canvas.transform);
            var s = U.Shape(rt, Theme.Bg0, Theme.Bg0, 0f);
            s.Feather = 0f;
            _i._g = U.Group(canvas.gameObject);
            _i._g.blocksRaycasts = false; _i._g.interactable = false; _i._g.alpha = 0f;
            canvas.enabled = false;
            SceneManager.sceneLoaded += (sc, mode) => { if (_i != null) _i.FadeIn(); };
        }

        void FadeIn()
        {
            var canvas = GetComponent<Canvas>();
            canvas.enabled = true;
            Tw.Kill(_g);
            _g.alpha = 1f;
            Tw.Fade(_g, 1f, 0f, 0.4f, Ease.OutQuad, 0.05f).OnComplete(() => { if (canvas != null) canvas.enabled = false; });
        }
    }

    /// <summary>
    /// Arayüz parçacıkları: konfeti ve parıltı patlaması. Havuzlu UiShape'ler; yerçekimi, dönme ve solma (gerçek zamanla).
    /// </summary>
    public sealed class UiBurst : MonoBehaviour
    {
        sealed class P { public RectTransform Rt; public UiShape Shape; public Vector2 V; public float Spin, Life, Age, Gravity, Size; public bool Active; }

        readonly List<P> _pool = new List<P>();
        static readonly Color[] ConfettiColors = { Theme.Accent, Theme.AccentHi, Theme.Gold, Color.white, Theme.Hex(0xE8EDF5), Theme.Cyan };

        public static UiBurst On(RectTransform parent)
        {
            var b = parent.GetComponentInChildren<UiBurst>(true);
            if (b != null) return b;
            var rt = U.Stretch("Burst", parent);
            return rt.gameObject.AddComponent<UiBurst>();
        }

        P Get()
        {
            foreach (var p in _pool) if (!p.Active) return p;
            var rt = U.Rect("p", transform, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(16, 16));
            var s = rt.gameObject.AddComponent<UiShape>();
            s.raycastTarget = false; s.Feather = 1f;
            var np = new P { Rt = rt, Shape = s };
            _pool.Add(np);
            return np;
        }

        /// <summary>Konfeti: noktadan yukarı ve yana saçılır, sonra düşer (dar şeritler).</summary>
        public void Confetti(Vector2 at, int count = 50, float power = 1f)
        {
            for (int i = 0; i < count; i++)
            {
                var p = Get();
                float a = UnityEngine.Random.Range(40f, 140f) * Mathf.Deg2Rad;
                float sp = UnityEngine.Random.Range(900f, 1800f) * power;
                p.V = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * sp;
                p.Gravity = -2400f; p.Spin = UnityEngine.Random.Range(-600f, 600f);
                p.Life = UnityEngine.Random.Range(1.6f, 2.6f); p.Age = 0f; p.Active = true;
                float w = UnityEngine.Random.Range(8f, 14f), h = UnityEngine.Random.Range(24f, 40f);
                p.Rt.sizeDelta = new Vector2(w, h); p.Size = 1f;
                p.Rt.anchoredPosition = at; p.Rt.localRotation = Quaternion.Euler(0, 0, UnityEngine.Random.Range(0f, 360f));
                p.Rt.localScale = Vector3.one;
                var c = ConfettiColors[UnityEngine.Random.Range(0, ConfettiColors.Length)];
                p.Shape.Radius = 2f; p.Shape.SetSolid(c); p.Shape.color = Color.white;
                p.Rt.gameObject.SetActive(true);
            }
        }

        /// <summary>Parıltı: noktadan her yöne kısa ömürlü kıvılcımlar.</summary>
        public void Sparkle(Vector2 at, Color c, int count = 14, float radius = 320f)
        {
            for (int i = 0; i < count; i++)
            {
                var p = Get();
                float a = UnityEngine.Random.Range(0f, 2f * Mathf.PI);
                float sp = UnityEngine.Random.Range(0.4f, 1f) * radius / 0.5f;
                p.V = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * sp;
                p.Gravity = -200f; p.Spin = 0f; p.Life = UnityEngine.Random.Range(0.3f, 0.5f); p.Age = 0f; p.Active = true;
                float s = UnityEngine.Random.Range(6f, 14f);
                p.Rt.sizeDelta = new Vector2(s, s); p.Size = 1f;
                p.Rt.anchoredPosition = at; p.Rt.localRotation = Quaternion.identity; p.Rt.localScale = Vector3.one;
                p.Shape.Radius = s; p.Shape.SetSolid(Color.Lerp(c, Color.white, UnityEngine.Random.value * 0.5f)); p.Shape.color = Color.white;
                p.Rt.gameObject.SetActive(true);
            }
        }

        void Update()
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            foreach (var p in _pool)
            {
                if (!p.Active) continue;
                p.Age += dt;
                if (p.Age >= p.Life) { p.Active = false; p.Rt.gameObject.SetActive(false); continue; }
                p.V.y += p.Gravity * dt;
                p.V *= 1f - 1.2f * dt;
                p.Rt.anchoredPosition += p.V * dt;
                p.Rt.Rotate(0f, 0f, p.Spin * dt);
                float k = p.Age / p.Life;
                p.Shape.color = new Color(1f, 1f, 1f, k < 0.75f ? 1f : 1f - (k - 0.75f) / 0.25f);
            }
        }
    }
}
