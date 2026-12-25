using UnityEngine;

namespace ApexBrake.UIKit
{
    /// <summary>Arayüz saati: oyun duraklasa da akar; sahne yüklenirken takılan kare animasyonu atlatmaz, çekimde video hızıyla ilerler.</summary>
    public static class Zaman
    {
        public static float Dt => Time.captureFramerate > 0 ? 1f / Time.captureFramerate : Mathf.Min(Time.unscaledDeltaTime, 0.05f);
    }
}
