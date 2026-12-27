using UnityEngine;

namespace ApexBrake.Racing
{
    public enum DriveLayout { RearWheel, AllWheel, FrontWheel }

    /// <summary>
    /// Aracın yalnızca fiziksel değerleri. Davranış (hızlanma, fren, kayma, uçma, takla) bunlardan ve
    /// pist geometrisinden doğar; hiçbir hız eşiği yoktur.
    /// </summary>
    [CreateAssetMenu(menuName = "Apex Brake/Vehicle Config")]
    public sealed class VehicleConfig : ScriptableObject
    {
        [Header("Govde")]
        public float mass = 1000f;                          // kg
        [Tooltip("Ağırlık merkezi: teker temas düzleminin üstünde (m)")]
        public float centerOfMassHeight = 0.46f;
        [Tooltip("Ağırlık merkezi: dingil ortasından ileri (m)")]
        public float centerOfMassForward = 0f;
        public Vector3 bodySize = new Vector3(1.8f, 0.5f, 4.1f);
        public float bodyGroundClearance = 0.3f;            // gövde kutusunun alt yüzü (dinlenmede, m)
        public Vector3 cabinSize = new Vector3(1.45f, 0.45f, 2.0f);
        [Tooltip("Gövdenin (sac) zemine sürtünmesi; kayan/devrilen gövde için")]
        public float bodyFriction = 0.35f;

        [Header("Tekerlek")]
        public float wheelBase = 2.6f;
        public float trackWidth = 1.7f;
        public float wheelRadius = 0.34f;
        public float wheelMass = 20f;

        [Header("Motor")]
        [Tooltip("Tekerleklere toplam itiş kuvveti, düşük hızda (N)")]
        public float engineForce = 9000f;                  // ≈ 0,9 g kalkış: dört çeker yarış arabası
        [Tooltip("Motor gücünün bittiği hız (m/s): itiş bu hıza yaklaştıkça azalır, burada sıfırdır")]
        public float topSpeed = 56f;
        [Tooltip("İtiş eğrisi üssü: F = engineForce * (1 - (v/topSpeed)^n)")]
        public float torqueCurveExponent = 2f;
        public DriveLayout drive = DriveLayout.AllWheel;
        [Range(0f, 1f), Tooltip("Dört çekerde arka dingile giden pay")]
        public float rearDriveShare = 0.75f;                // arkaya ağırlıklı dört çeker

        [Header("Cekis kontrolu (TCS)")]
        [Tooltip("Gerçek arabalardaki gibi: çekiş tekeri patinaja girince motor torku kısılır (yanal kaymaya, frene, direksiyona dokunmaz)")]
        public bool tractionControl = true;
        [Tooltip("Bu ileri kaymanın (patinaj) üstünde tork kısılır")]
        public float tcsSlip = 0.18f;
        [Tooltip("Eşiği aşan her 0,1 kayma için tork payından düşülen oran")]
        public float tcsGain = 0.6f;
        [Tooltip("Tork payının toparlanma hızı (1/sn)")]
        public float tcsRecover = 4f;
        [Tooltip("Stabilite kontrolü (yalnızca motor): yanal ivme tutunma bütçesini kullanınca itiş sürtünme çemberine sığacak kadar kısılır")]
        public bool stabilityControl = true;
        [Tooltip("Sistemin bildiği lastik tutunması (m/s², taban lastikte); Lastik yükseltmesiyle ölçeklenir")]
        public float escGrip = 9.2f;
        [Tooltip("Bütçenin kullanılan oranı (1'in altı: sınıra pay bırakır)")]
        public float escMargin = 0.95f;

        [Header("Fren")]
        [Tooltip("Dört tekerde toplam fren kuvveti (N)")]
        public float brakeForce = 14000f;                   // ABS ile ≈ 1,2 g
        [Range(0f, 1f)] public float frontBrakeShare = 0.65f; // geç frende ağırlık öne kayar, arka hafifler (gerçek drift başlangıcı)
        [Tooltip("Fren basıncının lastik yüküne göre tavanı: 1 = düz yolda tepe tutunma")]
        public float brakeBalance = 1.15f;
        [Tooltip("Kilitlenen tekerin fren torkunu kısar (yalnızca tork sınırlar)")]
        public bool abs = true;
        public float absSlip = 0.3f;
        [Range(0f, 1f), Tooltip("ABS'in basıncı en çok ne kadar bıraktığı (yan yüksüz lastikte)")]
        public float absRelease = 0.85f;
        [Tooltip("Motor kapalıyken (geri sayım) tekerleri tutan tork (Nm)")]
        public float holdBrakeTorque = 4000f;
        [Tooltip("Fren basıncının dolma / boşalma süresi (sn): gerçek hidrolik gibi")]
        public float brakeRise = 0.09f, brakeFall = 0.05f;

        [Header("Fren enerjisi (geri kazanım)")]
        [Range(0f, 1f), Tooltip("Dönen tekerin frene yaptığı işin depoya giden payı (düzlükte frende hız enerjisinin ≈ %35'i)")]
        public float recoverShare = 0.45f;
        [Tooltip("Deponun aldığı en çok enerji (J)")]
        public float energyCapacity = 160000f;
        [Tooltip("Fren bırakılınca tekerlere verilen ek güç (W)")]
        public float releasePower = 80000f;

        [Header("Hava")]
        [Tooltip("Hava direnci F = c v^2 (N)")]
        public float dragCoefficient = 0.42f;                  // ½ρCdA, gerçek araba değeri
        [Tooltip("Aşağı bastırma F = k v^2 (N)")]
        public float downforceCoefficient = 1f;
        [Tooltip("Yuvarlanma direnci katsayısı (ağırlığın oranı)")]
        public float rollingResistance = 0.012f;

        [Header("Suspansiyon")]
        public float suspensionDistance = 0.3f;
        public float spring = 30000f;
        public float damper = 3500f;
        [Range(0f, 1f)] public float targetPosition = 0.3f;
        [Tooltip("Viraj denge çubuğu (N / tam sıkışma farkı)")]
        public float antiRoll = 3000f;

        [Header("Lastik (ileri)")]
        public float fwdExtremumSlip = 0.4f;
        public float fwdExtremumValue = 1f;
        public float fwdAsymptoteSlip = 0.8f;
        public float fwdAsymptoteValue = 0.65f;
        public float fwdStiffness = 1.08f;

        [Header("Lastik (yanal)")]
        public float sideExtremumSlip = 0.2f;
        public float sideExtremumValue = 1f;
        public float sideAsymptoteSlip = 0.75f;
        public float sideAsymptoteValue = 0.82f;
        public float frontSideStiffness = 1.10f;
        public float rearSideStiffness = 1.17f;             // önden biraz yüksek (yol arabası gibi sınırda önden kayar); geç frende ağırlık öne geçince arka hafifler

        [Header("Direksiyon")]
        public float maxSteerAngle = 34f;                   // derece
        public float steerRate = 200f;                      // derece / sn

        [Header("Yercekimi")]
        [Tooltip("Araca uygulanan yerçekimi çarpanı (ek kuvvet olarak); 1 = gerçek dünya")]
        public float gravityMultiplier = 1f;               // gerçek yerçekimi (tutunma ≈ 1 g, gerçek uçuş)

        [Header("Havada (rampa ucusu)")]
        [Tooltip("Dört teker havadayken burun yunuslama hızının sönümü (1/sn); rampa dudağında kazanılan öne dönmeyi frenler")]
        public float airPitchDamping = 5f;
        [Tooltip("Havadayken burnun hedef açıya hizalanma sertliği (1/sn²)")]
        public float airPitchAlign = 14f;
        [Tooltip("Hedef açı: 0 = yatay, 1 = tam uçuş yönü (inişte burun en çok bu oranla aşağı bakar)")]
        [Range(0f, 1f)] public float airPitchFollow = 0.3f;

        [Header("Drift algılama (yalnızca ölçüm: gösterge, duman, iz; fiziğe etkisi yok)")]
        public bool driftEnabled = true;
        [Tooltip("Gerçek kayma açısı (gövde ile hız yönü arası, derece) bunu aşınca drift sayılır; exit'in altına inince biter")]
        public float driftEnterAngle = 10f, driftExitAngle = 6f;
        [Tooltip("Bu açının üstü drift değil savrulmadır")]
        public float driftSpinAngle = 75f;
        [Tooltip("Drift için en düşük hız (m/s)")]
        public float driftMinSpeed = 12f;
    }

    /// <summary>Yükseltmeler: 1 = taban. Motor kuvvetine, hız tavanına, lastik sürtünmesine ve fren enerjisine çarpan olarak uygulanır.</summary>
    [System.Serializable]
    public struct VehicleUpgrades
    {
        public float Engine, TopSpeed, Tire;
        [UnityEngine.Tooltip("Frenden kazanılan enerjinin çarpanı; 0 = verilmemiş (taban)")]
        public float Energy;
        public float EnergyFactor => Energy > 0f ? Energy : 1f;
        public static VehicleUpgrades Base => new VehicleUpgrades { Engine = 1f, TopSpeed = 1f, Tire = 1f, Energy = 1f };
        public static VehicleUpgrades From(Game.PhysicsFactors f) => new VehicleUpgrades { Engine = f.Engine, TopSpeed = f.TopSpeed, Tire = f.Tire, Energy = f.Energy };
        public static VehicleUpgrades operator *(VehicleUpgrades a, VehicleUpgrades b) =>
            new VehicleUpgrades { Engine = a.Engine * b.Engine, TopSpeed = a.TopSpeed * b.TopSpeed, Tire = a.Tire * b.Tire, Energy = a.EnergyFactor * b.EnergyFactor };
    }
}
