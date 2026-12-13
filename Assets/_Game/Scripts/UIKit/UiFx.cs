using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ApexBrake.UIKit
{
    /// <summary>Arayüz geri bildirim kancaları (ses ve titreşim oyun katmanında bağlanır; UIKit oyuna bağımlı değildir).</summary>
    public static class UiFeedback
    {
        public static Action Press;          // düğmeye basıldı (tık sesi)
        public static Action<float> Haptic;  // titreşim (0..1 güç)
        public static void Tap() { Press?.Invoke(); Haptic?.Invoke(0.25f); }
    }

    /// <summary>Basınca ezilir, bırakınca esneyerek geri gelir. Pasif düğmede küçük bir sallanma.</summary>
    public sealed class PressFx : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler
    {
        public float pressed = 0.92f;
        public bool sound = true;
        Selectable _sel;
        bool _down;
        Vector3 _base = Vector3.one;

        void Awake() { _sel = GetComponent<Selectable>(); _base = transform.localScale == Vector3.zero ? Vector3.one : transform.localScale; }

        bool Interactable => _sel == null || (_sel.interactable && _sel.isActiveAndEnabled);

        public void OnPointerDown(PointerEventData e)
        {
            _down = true;
            if (!Interactable) { Tw.Shake((RectTransform)transform, 10f, 0.25f); return; }
            Tw.Kill(transform, "press");
            Tw.Scale(transform, transform.localScale, _base * pressed, 0.08f, Ease.OutQuad).SetTag("press");
            if (sound) UiFeedback.Tap();
        }

        public void OnPointerUp(PointerEventData e) => Release();
        public void OnPointerExit(PointerEventData e) { if (_down) Release(); }

        void Release()
        {
            if (!_down) return;
            _down = false;
            Tw.Kill(transform, "press");
            Tw.Scale(transform, transform.localScale, _base, 0.32f, Ease.OutBack).SetTag("press");
        }

        void OnDisable() { _down = false; transform.localScale = _base; }
    }

    /// <summary>Hafif nefes alma (dikkat çekmesi gereken ana düğme). PressFx ile çakışmasın diye düğmenin sarmalayıcısına konur.</summary>
    public sealed class Pulse : MonoBehaviour
    {
        public float amount = 0.04f, period = 1.4f;
        float _t;
        void Update()
        {
            _t += Time.unscaledDeltaTime;
            float s = 1f + amount * (0.5f + 0.5f * Mathf.Sin(_t * 2f * Mathf.PI / period));
            transform.localScale = new Vector3(s, s, 1f);
        }
        void OnDisable() => transform.localScale = Vector3.one;
    }

    /// <summary>Düğmenin üstünden periyodik geçen çapraz parıltı şeridi (maske içinde).</summary>
    public sealed class Shine : MonoBehaviour
    {
        public RectTransform band;
        public float period = 2.6f, sweep = 0.55f;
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
    }

    /// <summary>Sürekli döndürür (ödül ışınları, yükleniyor).</summary>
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
    /// Arayüz parçacıkları: konfeti ve parıltı patlaması. Havuzlu UiShape'ler; yerçekimi, dönme ve solma (gerçek zamanla).
    /// </summary>
    public sealed class UiBurst : MonoBehaviour
    {
        sealed class P { public RectTransform Rt; public UiShape Shape; public Vector2 V; public float Spin, Life, Age, Gravity, Size; public bool Active; }

        readonly List<P> _pool = new List<P>();
        static readonly Color[] ConfettiColors = { Theme.Accent, Theme.Yellow, Theme.Cyan, Theme.Green, Theme.Purple, Theme.Red, Color.white };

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

        /// <summary>Konfeti: noktadan yukarı ve yana saçılır, sonra düşer.</summary>
        public void Confetti(Vector2 at, int count = 60, float power = 1f)
        {
            for (int i = 0; i < count; i++)
            {
                var p = Get();
                float a = UnityEngine.Random.Range(35f, 145f) * Mathf.Deg2Rad;
                float sp = UnityEngine.Random.Range(900f, 1900f) * power;
                p.V = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * sp;
                p.Gravity = -2600f; p.Spin = UnityEngine.Random.Range(-720f, 720f);
                p.Life = UnityEngine.Random.Range(1.6f, 2.6f); p.Age = 0f; p.Active = true;
                float w = UnityEngine.Random.Range(14f, 26f), h = UnityEngine.Random.Range(26f, 44f);
                p.Rt.sizeDelta = new Vector2(w, h); p.Size = 1f;
                p.Rt.anchoredPosition = at; p.Rt.localRotation = Quaternion.Euler(0, 0, UnityEngine.Random.Range(0f, 360f));
                p.Rt.localScale = Vector3.one;
                var c = ConfettiColors[UnityEngine.Random.Range(0, ConfettiColors.Length)];
                p.Shape.Radius = 3f; p.Shape.SetSolid(c); p.Shape.color = Color.white;
                p.Rt.gameObject.SetActive(true);
            }
        }

        /// <summary>Parıltı: noktadan her yöne kısa ömürlü yuvarlak kıvılcımlar.</summary>
        public void Sparkle(Vector2 at, Color c, int count = 18, float radius = 420f)
        {
            for (int i = 0; i < count; i++)
            {
                var p = Get();
                float a = UnityEngine.Random.Range(0f, 2f * Mathf.PI);
                float sp = UnityEngine.Random.Range(0.4f, 1f) * radius / 0.5f;
                p.V = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * sp;
                p.Gravity = -300f; p.Spin = 0f; p.Life = UnityEngine.Random.Range(0.35f, 0.6f); p.Age = 0f; p.Active = true;
                float s = UnityEngine.Random.Range(10f, 22f);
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
