using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Oyunun ses kayıtları (Resources/Ses/SesBankasi; Editor/SesYapimi doldurur). Yoksa çağıranlar SfxSynth'in kodla ürettiği seslere döner.
    /// Klipler önceden belleğe açılmaz: çalınan yüklenir.
    /// </summary>
    public sealed class SesBankasi : ScriptableObject
    {
        /// <summary>Motor türü: dört devirde ayrı kayıt (azami devrin <see cref="Bantlar"/> payları), gazda ve gaz kesikken.</summary>
        [System.Serializable] public struct Motor { public string ad; public float azami; public AudioClip[] gaz, bos; public bool Var => gaz != null && gaz.Length == Bantlar.Length && gaz[0] != null; }
        public static readonly float[] Bantlar = { .17f, .37f, .63f, .92f };

        public Motor[] motorlar;
        [Tooltip("Dünya sırasıyla")] public AudioClip[] ortam, zemin, kayma;
        public AudioClip[] carpma, inis, patlak, sacilma;
        public AudioClip sarj, bosal, gecis, ustGecit;
        [Tooltip("Müzik: 0 menü, sonra şehir, kanyon, doğa, neon; b katmanı heyecanla açılır")] public AudioClip[] muzikA, muzikB;
        public AudioClip surtunme, ruzgar, vites, turbo, tik, hata, satinal, yukselt, acilis, geriSayim, basla, kazandin, kaybettin;

        // dünya sırasıyla müzik: 1 şehir, 2 kanyon, 3 doğa, 4 neon
        const string Muzikler = "13313132234424414";
        /// <summary>Dünyanın müziği (dizin).</summary>
        public static int MuzikSec(int dunya) => Muzikler[Mathf.Clamp(dunya - 1, 0, Muzikler.Length - 1)] - '0';

        static SesBankasi _i; static bool _arandi;
        public static SesBankasi I { get { if (_i == null && !_arandi) { _arandi = true; _i = Resources.Load<SesBankasi>("Ses/SesBankasi"); } return _i; } }

        /// <summary>Çalan dünya (1..17): ortam ve zemin sesini seçer.</summary>
        public static int Dunya = 1;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() { _i = null; _arandi = false; Dunya = 1; }

        public static AudioClip Sec(AudioClip[] d, int i) => d == null || d.Length == 0 ? null : d[Mathf.Clamp(i, 0, d.Length - 1)];
        public static AudioClip Rastgele(AudioClip[] d) => d == null || d.Length == 0 ? null : d[Random.Range(0, d.Length)];
        /// <summary>Şiddet 0..1; üç kademe, her kademede iki kayıt.</summary>
        public static AudioClip Kademe(AudioClip[] d, float siddet) => Sec(d, Mathf.Clamp((int)(siddet * 3f), 0, 2) * 2 + Random.Range(0, 2));

        // 85 arabanın motoru (dünya başına beş): 0 V8 kamyonet, 1 kaslı V8, 2 çöl yarışçısı, 3 boksör, 4 turbo ralli, 5 dizel, 6 yüksek devirli spor, 7 elektrikli
        const string Turler = "64146" + "64466" + "44346" + "22356" + "24436" + "61436" + "15651" + "44463" + "14246" + "61656" + "12144" + "41644" + "64477" + "15106" + "44557" + "76477" + "77276";
        /// <summary>Dünyanın (1..17) arabasının (0..4) motoru.</summary>
        public Motor MotorSec(int dunya, int araba)
        {
            if (motorlar == null || motorlar.Length == 0) return default;
            int i = Mathf.Clamp((dunya - 1) * 5 + araba, 0, Turler.Length - 1); return motorlar[Mathf.Clamp(Turler[i] - '0', 0, motorlar.Length - 1)];
        }
    }
}
