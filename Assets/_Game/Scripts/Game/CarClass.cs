using System;
using System.Collections.Generic;

namespace ApexBrake.Game
{
    /// <summary>
    /// Araç sınıfı: modelin temel karakteri. Bir bölümdeki tüm araçlar aynı sınıftır (yalnızca boyaları farklı); sınıf vites
    /// kutusunu ve güç çarpanlarını belirler, yükseltmeler bunun üstüne çarpılır. Hızlı sınıflar daha kısa vites geçişi yapar.
    /// </summary>
    public sealed class CarClass
    {
        public readonly string Id;
        public readonly string NameKey;
        public readonly int Gears;
        public readonly double ShiftTime;
        public readonly double Engine, TopSpeed;
        /// <summary>Motor sesi perdesi çarpanı (büyük motor kalın, spor ince).</summary>
        public readonly double SoundPitch;

        public CarClass(string id, int gears, double shiftTime, double engine, double topSpeed, double soundPitch)
        {
            Id = id; NameKey = "car_" + id; Gears = gears; ShiftTime = shiftTime; Engine = engine; TopSpeed = topSpeed; SoundPitch = soundPitch;
        }

        public GearboxSpec Gearbox() => new GearboxSpec { Gears = Gears, ShiftTime = ShiftTime };
        public PhysicsFactors Factors => new PhysicsFactors((float)Engine, (float)TopSpeed, 1f);
    }

    public static class CarClasses
    {
        public static readonly CarClass Van = new CarClass("van", 4, 0.40, 0.96, 0.97, 0.85);
        public static readonly CarClass Pickup = new CarClass("pickup", 4, 0.36, 0.98, 0.98, 0.80);
        public static readonly CarClass Hatchback = new CarClass("hatchback", 5, 0.30, 1.00, 0.99, 1.05);
        public static readonly CarClass Classic = new CarClass("classic", 4, 0.32, 1.01, 1.00, 0.90);
        public static readonly CarClass Police = new CarClass("police", 5, 0.25, 1.02, 1.01, 1.00);
        public static readonly CarClass Muscle = new CarClass("muscle", 5, 0.22, 1.04, 1.02, 0.78);
        public static readonly CarClass Sport = new CarClass("sport", 6, 0.15, 1.04, 1.03, 1.15);

        public static readonly IReadOnlyList<CarClass> All = new[] { Van, Pickup, Hatchback, Classic, Police, Muscle, Sport };

        /// <summary>Bölüme göre sınıf (her dünyada aynı sıra): yavaş ve uzun vitesliden hızlı ve kısa vitesliye. Görünen araba dünyanın paketinden gelir.</summary>
        static readonly CarClass[] ByLevel = { Van, Pickup, Hatchback, Hatchback, Classic, Police, Police, Muscle, Sport, Sport };

        public static CarClass ForLevel(int world, int level)
        {
            if (world < 1 || world > LevelCatalog.WorldCount) throw new ArgumentOutOfRangeException(nameof(world));
            if (level < 1 || level > ByLevel.Length) throw new ArgumentOutOfRangeException(nameof(level));
            return ByLevel[level - 1];
        }

        public static CarClass Find(string id)
        {
            foreach (var c in All) if (c.Id == id) return c;
            return null;
        }
    }
}
