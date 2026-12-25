using System;
using System.Collections.Generic;

namespace ApexBrake.Game
{
    /// <summary>
    /// Arabanın huyu: güç, azami hız, tutunma, frenden kazandığı enerji ve vites kutusu. Yükseltmeler bunun üstüne çarpılır. Her dünyanın beş
    /// arabası beş ayrı huydandır; hiçbiri her pistte en iyisi değildir: ortalama süreleri eşittir (<see cref="LapModel"/> ile dengelendi), pistin
    /// tutunması ve şekli hangisinin önde olacağını değiştirir.
    /// </summary>
    public sealed class CarClass
    {
        public readonly string Id, NameKey, InfoKey;
        public readonly int Gears;
        public readonly double ShiftTime, Engine, TopSpeed, Tire, Energy;
        /// <summary>Motor sesi perdesi çarpanı.</summary>
        public readonly double SoundPitch;

        public CarClass(string id, int gears, double shiftTime, double engine, double topSpeed, double tire, double energy, double soundPitch)
        {
            Id = id; NameKey = "huy_" + id; InfoKey = "huy_" + id + "_ne"; Gears = gears; ShiftTime = shiftTime;
            Engine = engine; TopSpeed = topSpeed; Tire = tire; Energy = energy; SoundPitch = soundPitch;
        }

        public GearboxSpec Gearbox() => new GearboxSpec { Gears = Gears, ShiftTime = ShiftTime };
        public PhysicsFactors Factors => new PhysicsFactors((float)Engine, (float)TopSpeed, (float)Tire, (float)Energy);
    }

    public static class CarClasses
    {
        public static readonly CarClass Dengeli = new CarClass("dengeli", 5, 0.21, 1.00, 1.00, 1.00, 1.00, 1.00);
        public static readonly CarClass Guclu = new CarClass("guclu", 5, 0.24, 1.25, 1.00, 0.994, 0.80, 0.90);
        public static readonly CarClass Cevik = new CarClass("cevik", 5, 0.18, 0.80, 0.95, 1.032, 0.90, 1.08);
        public static readonly CarClass Hizli = new CarClass("hizli", 6, 0.18, 1.03, 1.10, 0.995, 0.90, 1.06);
        public static readonly CarClass Frenci = new CarClass("frenci", 6, 0.20, 0.95, 0.97, 1.004, 1.70, 1.00);

        public static readonly IReadOnlyList<CarClass> All = new[] { Dengeli, Guclu, Cevik, Hizli, Frenci };

        public static CarClass Find(string id)
        {
            foreach (var c in All) if (c.Id == id) return c;
            return null;
        }
    }

    /// <summary>85 araba: dünya başına beş yer. Kimlik = (dünya − 1) × 5 + yer. Beşinci yer patronun arabasıdır.</summary>
    public static class Cars
    {
        public const int PerWorld = 5, BossSlot = 4;
        /// <summary>İkinci ve üçüncü arabayı açan bölümler, dördüncüyü açan yıldız sayısı.</summary>
        public const int SecondAt = 4, ThirdAt = 7, FourthStars = 18;

        // dünya sırasıyla arabaların huyu (CarClasses.All dizini)
        const string Huylar = "02143" + "30241" + "40123" + "01243" + "04123" + "34021" + "01342" + "12430" + "10423" + "20413" + "02143" + "21304" + "01243" + "02413" + "20413" + "40213" + "30241";

        public static int Count => LevelCatalog.WorldCount * PerWorld;
        public static int Id(int world, int slot) => (world - 1) * PerWorld + slot;
        public static int World(int car) => Math.Max(0, Math.Min(Count - 1, car)) / PerWorld + 1;
        public static int Slot(int car) => Math.Max(0, Math.Min(Count - 1, car)) % PerWorld;
        public static CarClass Class(int car) => CarClasses.All[Huylar[Math.Max(0, Math.Min(Huylar.Length - 1, car))] - '0'];
        public static CarClass Class(int world, int slot) => Class(Id(world, slot));

        /// <summary>
        /// Araba oyuncunun mu: ilki dünya açılınca, ikincisi ve üçüncüsü bölüm kazanınca, dördüncüsü o dünyada yıldız toplayınca, beşincisi
        /// patronu yenince. Ayrıca kaydedilmez; ilerlemeden çıkar.
        /// </summary>
        public static bool Owned(GameState s, int car)
        {
            if (car < 0 || car >= Count) return false;
            int w = World(car); if (!Progression.WorldOpen(s, w)) return false; var p = s.Worlds[w - 1];
            switch (Slot(car))
            {
                case 0: return true;
                case 1: return p.BestRank[SecondAt - 1] == 1;
                case 2: return p.BestRank[ThirdAt - 1] == 1;
                case 3: return p.StarCount >= FourthStars;
                default: return p.Completed;
            }
        }

        public static List<int> OwnedList(GameState s)
        {
            var l = new List<int>();
            for (int i = 0; i < Count; i++) if (Owned(s, i)) l.Add(i);
            return l;
        }
    }
}
