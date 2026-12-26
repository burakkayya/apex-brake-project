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

    /// <summary>
    /// Gövde türünün gerçek ölçüleri: ağırlık merkezi, ağırlık dağılımı, çekiş, hava ve yay. Hız ya da sonuç yazmaz; cipin yatması, arkadan
    /// motorlunun savrulması, prototipin yere yapışması bu sayılardan fizikte kendiliğinden çıkar. Değerler sınıflarının gerçek arabalarına göredir; yüksek olanlar yarış için alçaltılmıştır.
    /// </summary>
    public sealed class CarBody
    {
        /// <summary>Ağırlık merkezi: yerden yüksekliği ve dingil ortasından ileri kayması (m).</summary>
        public readonly float ComHeight, ComForward;
        /// <summary>Motor gücünün arka tekerlere giden payı.</summary>
        public readonly float RearShare;
        /// <summary>Hava direnci ve aşağı bastırma katsayısı (N / (m/s)²); yay sertliği çarpanı.</summary>
        public readonly float Drag, Downforce, Spring;
        /// <summary>Frende kalkan kanadın eklediği direnç ve bastırma katsayısı.</summary>
        public readonly float WingDrag, WingLoad;

        CarBody(float h, float fwd, float rear, float drag, float down, float spring, bool wing)
        {
            ComHeight = wing ? h - .02f : h; ComForward = fwd; RearShare = rear; Drag = wing ? drag + .04f : drag; Downforce = wing ? down + .5f : down;
            Spring = wing ? spring * 1.1f : spring; WingDrag = wing ? .26f : .12f; WingLoad = wing ? .45f : .15f;
        }

        // sırayla: coupe, kas, hatchback, sedan, station, SUV, cip, pikap, süper, hiper, prototip, arkadan motorlu, klasik, 80'ler, roadster, buggy, elektrikli, yüksek coupe, shooting brake
        static readonly float[,] T =
        {
            { .46f, .00f, .72f, .41f, .90f, 1.05f }, { .48f, .06f, .82f, .45f, .80f, .92f }, { .50f, .12f, .50f, .43f, .85f, 1.00f }, { .49f, .03f, .72f, .41f, .85f, 1.00f },
            { .51f, -.02f, .68f, .42f, .80f, .95f }, { .51f, .04f, .56f, .49f, .80f, .88f }, { .53f, .03f, .52f, .52f, .75f, .82f }, { .51f, .10f, .62f, .51f, .75f, .86f },
            { .40f, -.09f, .76f, .40f, 1.25f, 1.20f }, { .38f, -.09f, .74f, .41f, 1.40f, 1.30f }, { .38f, -.08f, .78f, .42f, 1.35f, 1.35f }, { .44f, -.14f, .80f, .40f, 1.00f, 1.12f },
            { .47f, .00f, .84f, .42f, .65f, .86f }, { .48f, .06f, .74f, .43f, .80f, 1.00f }, { .43f, .00f, .80f, .42f, .80f, 1.02f }, { .47f, -.13f, .84f, .48f, .55f, .76f },
            { .39f, .00f, .64f, .37f, .90f, 1.05f }, { .53f, .00f, .64f, .45f, .70f, .85f }, { .48f, .00f, .74f, .40f, .85f, 1.00f },
        };
        static readonly CarBody[] _duz = new CarBody[T.GetLength(0)], _kanatli = new CarBody[T.GetLength(0)];

        /// <summary>a..s: gövde türü; büyük harf: yarış kanatlı.</summary>
        internal static CarBody Of(char c)
        {
            bool wing = c < 'a'; int i = (wing ? c - 'A' : c - 'a'); var d = wing ? _kanatli : _duz;
            return d[i] ?? (d[i] = new CarBody(T[i, 0], T[i, 1], T[i, 2], T[i, 3], T[i, 4], T[i, 5], wing));
        }
    }

    /// <summary>85 araba: dünya başına beş yer. Kimlik = (dünya − 1) × 5 + yer. Beşinci yer patronun arabasıdır.</summary>
    public static class Cars
    {
        public const int PerWorld = 5, BossSlot = 4;
        /// <summary>İkinci ve üçüncü arabayı açan bölümler, dördüncüyü açan yıldız sayısı.</summary>
        public const int SecondAt = 4, ThirdAt = 7, FourthStars = 18;

        // dünya sırasıyla arabaların huyu (CarClasses.All dizini)
        const string Huylar = "02143" + "20431" + "30124" + "31240" + "20413" + "14203" + "31042" + "12430" + "30214" + "01243" + "02314" + "14302" + "14203" + "01423" + "23014" + "14203" + "23014";

        // gövde türleri: ArtSource/tools/oto/araba85.py ile aynı sıra
        const string Govdeler = "acbdi" + "ADLKm" + "Aescf" + "rhpgf" + "cDgeI" + "oqgms" + "bhdfn" + "AclKm" + "jirbf" + "abisj" + "rpbog" + "Nhadc" + "aqcdi" + "ghfnr" + "clarq" + "jqcai" + "Kigjf";
        public static CarBody Body(int car) => CarBody.Of(Govdeler[Math.Max(0, Math.Min(Govdeler.Length - 1, car))]);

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
