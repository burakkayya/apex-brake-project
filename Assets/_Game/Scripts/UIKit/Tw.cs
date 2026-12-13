using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ApexBrake.UIKit
{
    public enum Ease { Linear, InQuad, OutQuad, InOutQuad, OutCubic, InCubic, InOutSine, OutBack, InBack, OutElastic, OutBounce, OutExpo }

    /// <summary>Tek bir ara değer animasyonu. Sahibi yok edilince kendiliğinden düşer.</summary>
    public sealed class Tween
    {
        internal UnityEngine.Object Owner;
        internal bool HasOwner;
        internal float Duration, Delay, Time;
        internal Ease Ease;
        internal Action<float> Set;
        internal Action Done;
        internal bool Killed;
        internal int Loops;          // 0 = bir kez, -1 = sonsuz
        internal bool PingPong, Reverse;
        internal string Tag;

        public Tween OnComplete(Action a) { Done += a; return this; }
        public Tween SetLoops(int loops, bool pingPong = false) { Loops = loops; PingPong = pingPong; return this; }
        public Tween SetTag(string tag) { Tag = tag; return this; }
        public void Kill() => Killed = true;
        public bool Active => !Killed;
    }

    /// <summary>
    /// Hafif ara değer motoru (arayüz animasyonları için). Gerçek zamanla işler (duraklatmada da çalışır). Örnek:
    /// <c>Tw.Scale(rt, Vector3.zero, Vector3.one, 0.35f, Ease.OutBack)</c>.
    /// </summary>
    public static class Tw
    {
        sealed class Runner : MonoBehaviour
        {
            void Update() => Tick(UnityEngine.Time.unscaledDeltaTime);
        }

        static readonly List<Tween> _active = new List<Tween>(64);
        static readonly List<Tween> _pending = new List<Tween>(16);
        static Runner _runner;
        static bool _ticking;

        static void EnsureRunner()
        {
            if (_runner != null) return;
            var go = new GameObject("[Tw]") { hideFlags = HideFlags.HideAndDontSave };
            UnityEngine.Object.DontDestroyOnLoad(go);
            _runner = go.AddComponent<Runner>();
        }

        public static int ActiveCount => _active.Count;

        public static Tween To(UnityEngine.Object owner, float duration, Action<float> set, Ease ease = Ease.OutCubic, float delay = 0f)
        {
            EnsureRunner();
            var t = new Tween { Owner = owner, HasOwner = owner != null, Duration = Mathf.Max(0.0001f, duration), Delay = delay, Ease = ease, Set = set };
            if (delay <= 0f) set?.Invoke(0f);
            if (_ticking) _pending.Add(t); else _active.Add(t);
            return t;
        }

        public static Tween Delay(UnityEngine.Object owner, float seconds, Action then) =>
            To(owner, seconds, null, Ease.Linear).OnComplete(then);

        public static Tween Scale(Transform tr, Vector3 from, Vector3 to, float d, Ease e = Ease.OutBack, float delay = 0f)
        {
            if (tr == null) return null;
            if (delay > 0f) tr.localScale = from;
            return To(tr, d, k => { if (tr != null) tr.localScale = Vector3.LerpUnclamped(from, to, k); }, e, delay);
        }

        public static Tween Scale(Transform tr, float from, float to, float d, Ease e = Ease.OutBack, float delay = 0f) =>
            Scale(tr, Vector3.one * from, Vector3.one * to, d, e, delay);

        public static Tween Move(RectTransform rt, Vector2 from, Vector2 to, float d, Ease e = Ease.OutCubic, float delay = 0f)
        {
            if (rt == null) return null;
            if (delay > 0f) rt.anchoredPosition = from;
            return To(rt, d, k => { if (rt != null) rt.anchoredPosition = Vector2.LerpUnclamped(from, to, k); }, e, delay);
        }

        public static Tween Fade(CanvasGroup g, float from, float to, float d, Ease e = Ease.OutQuad, float delay = 0f)
        {
            if (g == null) return null;
            if (delay > 0f) g.alpha = from;
            return To(g, d, k => { if (g != null) g.alpha = Mathf.LerpUnclamped(from, to, k); }, e, delay);
        }

        public static Tween Color(Graphic gr, Color from, Color to, float d, Ease e = Ease.OutQuad, float delay = 0f)
        {
            if (gr == null) return null;
            return To(gr, d, k => { if (gr != null) gr.color = UnityEngine.Color.LerpUnclamped(from, to, k); }, e, delay);
        }

        public static Tween Rotate(Transform tr, float fromDeg, float toDeg, float d, Ease e = Ease.OutCubic, float delay = 0f)
        {
            if (tr == null) return null;
            return To(tr, d, k => { if (tr != null) tr.localRotation = Quaternion.Euler(0f, 0f, Mathf.LerpUnclamped(fromDeg, toDeg, k)); }, e, delay);
        }

        /// <summary>Kısa sarsıntı (örn. yetersiz para).</summary>
        public static Tween Shake(RectTransform rt, float strength = 18f, float d = 0.35f)
        {
            if (rt == null) return null;
            Vector2 basePos = rt.anchoredPosition;
            return To(rt, d, k =>
            {
                if (rt == null) return;
                float s = (1f - k) * strength * Mathf.Sin(k * Mathf.PI * 8f);
                rt.anchoredPosition = basePos + new Vector2(s, 0f);
            }, Ease.Linear).OnComplete(() => { if (rt != null) rt.anchoredPosition = basePos; });
        }

        /// <summary>Sahibine bağlı bütün animasyonları durdurur.</summary>
        public static void Kill(UnityEngine.Object owner, string tag = null)
        {
            if (owner == null) return;
            foreach (var t in _active) if (ReferenceEquals(t.Owner, owner) && (tag == null || t.Tag == tag)) t.Killed = true;
            foreach (var t in _pending) if (ReferenceEquals(t.Owner, owner) && (tag == null || t.Tag == tag)) t.Killed = true;
        }

        static void Tick(float dt)
        {
            _ticking = true;
            for (int i = 0; i < _active.Count; i++)
            {
                var t = _active[i];
                if (t.Killed || (t.HasOwner && t.Owner == null)) { t.Killed = true; continue; }
                float step = dt;
                if (t.Delay > 0f) { t.Delay -= step; if (t.Delay > 0f) continue; step = -t.Delay; t.Delay = 0f; }
                t.Time += step;
                float u = Mathf.Clamp01(t.Time / t.Duration);
                if (t.PingPong && t.Reverse) u = 1f - u;
                try { t.Set?.Invoke(Evaluate(t.Ease, u)); }
                catch (Exception e) { Debug.LogException(e); t.Killed = true; continue; }
                if (t.Time < t.Duration) continue;
                if (t.Loops != 0)
                {
                    if (t.Loops > 0) t.Loops--;
                    t.Time -= t.Duration;
                    t.Reverse = !t.Reverse;
                    continue;
                }
                t.Killed = true;
                try { t.Done?.Invoke(); } catch (Exception e) { Debug.LogException(e); }
            }
            _active.RemoveAll(x => x.Killed);
            _ticking = false;
            if (_pending.Count > 0) { _active.AddRange(_pending); _pending.Clear(); }
        }

        public static float Evaluate(Ease e, float x)
        {
            switch (e)
            {
                case Ease.Linear: return x;
                case Ease.InQuad: return x * x;
                case Ease.OutQuad: return 1f - (1f - x) * (1f - x);
                case Ease.InOutQuad: return x < 0.5f ? 2f * x * x : 1f - Mathf.Pow(-2f * x + 2f, 2f) / 2f;
                case Ease.OutCubic: return 1f - Mathf.Pow(1f - x, 3f);
                case Ease.InCubic: return x * x * x;
                case Ease.InOutSine: return -(Mathf.Cos(Mathf.PI * x) - 1f) / 2f;
                case Ease.OutBack: { const float c1 = 1.70158f, c3 = c1 + 1f; return 1f + c3 * Mathf.Pow(x - 1f, 3f) + c1 * Mathf.Pow(x - 1f, 2f); }
                case Ease.InBack: { const float c1 = 1.70158f, c3 = c1 + 1f; return c3 * x * x * x - c1 * x * x; }
                case Ease.OutElastic:
                {
                    if (x <= 0f) return 0f;
                    if (x >= 1f) return 1f;
                    const float c4 = 2f * Mathf.PI / 3f;
                    return Mathf.Pow(2f, -10f * x) * Mathf.Sin((x * 10f - 0.75f) * c4) + 1f;
                }
                case Ease.OutBounce:
                {
                    const float n1 = 7.5625f, d1 = 2.75f;
                    if (x < 1f / d1) return n1 * x * x;
                    if (x < 2f / d1) { x -= 1.5f / d1; return n1 * x * x + 0.75f; }
                    if (x < 2.5f / d1) { x -= 2.25f / d1; return n1 * x * x + 0.9375f; }
                    x -= 2.625f / d1; return n1 * x * x + 0.984375f;
                }
                case Ease.OutExpo: return x >= 1f ? 1f : 1f - Mathf.Pow(2f, -10f * x);
                default: return x;
            }
        }
    }
}
