using UnityEngine;
using UnityEngine.EventSystems;

namespace ApexBrake.UI
{
    /// <summary>Yana kaydırma: yeterince uzun çekişte bir kez bildirir (sola çekiş = sonraki, +1).</summary>
    public sealed class Kaydir : MonoBehaviour, IBeginDragHandler, IDragHandler, IEndDragHandler
    {
        public System.Action<int> Oldu; float _x; bool _bitti;
        public void OnBeginDrag(PointerEventData e) { _x = e.position.x; _bitti = false; }
        public void OnDrag(PointerEventData e)
        {
            float d = (e.position.x - _x) / Mathf.Max(1f, Screen.width); if (_bitti || Mathf.Abs(d) < .12f) return; _bitti = true; Oldu?.Invoke(d < 0f ? 1 : -1);
        }
        public void OnEndDrag(PointerEventData e) => _bitti = false;
    }
}
