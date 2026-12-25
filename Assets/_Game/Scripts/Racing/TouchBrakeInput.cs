using UnityEngine;
using UnityEngine.InputSystem;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Tek parmak: basılı tut = fren, yana kaydır = çizgi seç. Dokunuşun başında parmak yana gidiyorsa kaydırmadır (fren değil);
    /// parmak durunca fren başlar. Frendeyken de kaydırılabilir. Editor/masaüstünde sol fare tuşu, Space (fren) ve ok tuşları (çizgi).
    /// Olay yerine yoklanır: yarış başlamadan basılı tutulan parmak doğru okunur, bırakma kaçsa bile takılı kalmaz.
    /// </summary>
    [DefaultExecutionOrder(-100)]
    public sealed class TouchBrakeInput : MonoBehaviour
    {
        /// <summary>Test kancası: true iken fren basılı sayılır (Editor'den betikle doğrulama için).</summary>
        public bool ForceBrake;

        [Tooltip("Dokunuşun başında bu kadar (ekran genişliği oranı) yana giden parmak kaydırıyor sayılır")]
        public float swipeStart = 0.022f;
        [Tooltip("Kaydırma ancak dokunuşun ilk bu kadar saniyesinde tanınır; sonrası frendir (frende kaydırma sürer)")]
        public float swipeWindow = 0.2f;
        [Tooltip("Kaydıran parmak bu kadar (sn) durursa fren başlar")]
        public float restTime = 0.14f;
        [Tooltip("Duruyor sayılan en yüksek hız (ekran genişliği / sn)")]
        public float restSpeed = 0.12f;

        bool _down, _swipe, _brake; int _parmak;
        Vector2 _start, _last; float _t, _rest, _slide;

        public bool IsBraking => ForceBrake || _brake;
        /// <summary>Parmak şu an çizgi seçiyor (fren yok).</summary>
        public bool IsSliding => _swipe;

        /// <summary>Son çağrıdan beri kaydırma (ekran genişliği oranı, + sağ). Okununca sıfırlanır.</summary>
        public float TakeSlide() { float s = _slide; _slide = 0f; return s; }
        /// <summary>Test ve öğretici kancası: parmak kaydırmış gibi.</summary>
        public void AddSlide(float s) => _slide += s;

        void OnDisable() { _down = _swipe = _brake = false; _slide = 0f; }

        void Update()
        {
            float dt = Mathf.Max(Time.unscaledDeltaTime, 1e-4f);
            bool down = Pointer(out var pos, out int parmak); float w = Mathf.Max(1f, Screen.width);
            Step(down, pos / w, dt, parmak);
            if (Time.timeScale == 0f) { _slide = 0f; return; }   // duraklatma ekranındaki parmak çizgi seçmez
            var kb = Keyboard.current;
            if (kb == null) return;
            if (kb.spaceKey.isPressed) _brake = true; else if (!_down) _brake = false;
            float k = (kb.rightArrowKey.isPressed ? 1f : 0f) - (kb.leftArrowKey.isPressed ? 1f : 0f);
            _slide += k * 0.45f * dt;
        }

        /// <summary>Bir karelik parmak durumu (konum ekran genişliği oranında); parmak değişirse yeni dokunuş sayılır. Testler doğrudan çağırır.</summary>
        public void Step(bool down, Vector2 pos, float dt, int parmak = 0)
        {
            if (!down) { _down = _swipe = false; _brake = false; return; }
            if (!_down || parmak != _parmak) { _down = true; _parmak = parmak; _swipe = false; _start = _last = pos; _t = _rest = 0f; _brake = true; return; }
            float dx = pos.x - _last.x; _last = pos; _t += dt;
            if (!_swipe && _t <= swipeWindow && Mathf.Abs(pos.x - _start.x) > swipeStart && Mathf.Abs(pos.x - _start.x) > Mathf.Abs(pos.y - _start.y) * 0.6f) { _swipe = true; _rest = 0f; }
            _slide += dx;
            if (_swipe)
            {
                _rest = Mathf.Abs(dx) / dt < restSpeed ? _rest + dt : 0f;
                if (_rest >= restTime) _swipe = false;
            }
            _brake = !_swipe;
        }

        /// <summary>İzlenen parmak basılıysa o, değilse basılı ilk parmak (ya da fare).</summary>
        bool Pointer(out Vector2 pos, out int parmak)
        {
            pos = default; parmak = 0;
            var ts = Touchscreen.current;
            if (ts != null)
            {
                var touches = ts.touches; bool var = false;
                for (int i = 0; i < touches.Count; i++)
                {
                    if (!touches[i].press.isPressed) continue;
                    int no = touches[i].touchId.ReadValue(); if (var && no != _parmak) continue;
                    pos = touches[i].position.ReadValue(); parmak = no; var = true; if (_down && no == _parmak) break;
                }
                if (var) return true;
            }
            var mouse = Mouse.current;
            if (mouse != null && mouse.leftButton.isPressed) { pos = mouse.position.ReadValue(); return true; }
            return false;
        }
    }
}
