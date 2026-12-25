using UnityEngine;

namespace ApexBrake.UI
{
    /// <summary>Arayüz sahnelerinin ortak hazırlığı.</summary>
    public static class UiKit
    {
        /// <summary>Sahnede dokunuş işleyici yoksa kurar.</summary>
        public static void EnsureEventSystem()
        {
            if (Object.FindAnyObjectByType<UnityEngine.EventSystems.EventSystem>() != null) return;
            var es = new GameObject("EventSystem");
            es.AddComponent<UnityEngine.EventSystems.EventSystem>();
            es.AddComponent<UnityEngine.InputSystem.UI.InputSystemUIInputModule>();
        }
    }
}
