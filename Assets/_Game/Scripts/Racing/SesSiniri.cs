using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Dinleyicideki yumuşak sınırlayıcı: motor, lastik, çarpma ve müzik üst üste binince toplam ses 1'i aşıp cızırdamaz.
    /// 0,7'nin altındaki sese dokunmaz; üstünü yumuşakça 1'e yaklaştırır.
    /// </summary>
    [RequireComponent(typeof(AudioListener))]
    public sealed class SesSiniri : MonoBehaviour
    {
        const float Esik = .7f, Pay = .28f;

        public static float Sinirla(float x)
        {
            float a = x < 0f ? -x : x; if (a <= Esik) return x;
            float y = Esik + Pay * (1f - Mathf.Exp(-(a - Esik) / Pay)); return x < 0f ? -y : y;
        }

        void OnAudioFilterRead(float[] veri, int kanal) { for (int i = 0; i < veri.Length; i++) veri[i] = Sinirla(veri[i]); }
    }
}
