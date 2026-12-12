using System;

namespace ApexBrake.Game
{
    /// <summary>
    /// Vites kutusu ayarı. Vites bantları azami hızın kesridir: g. vitesin devir sınırındaki hızı (g/N)^Spread × azami hız;
    /// Spread, 1. vitesin sınırı <see cref="FirstGearTop"/> olacak şekilde seçilir (alt vitesler sık, üstler seyrek).
    /// </summary>
    public sealed class GearboxSpec
    {
        public int Gears = 5;
        /// <summary>Yukarı vites geçişinde motor gücünün kesik kaldığı süre (sn, taban güçte).</summary>
        public double ShiftTime = 0.28;
        /// <summary>1. vitesin devir sınırındaki hızı / azami hız.</summary>
        public double FirstGearTop = 0.30;
        /// <summary>Normalize devir (1 = devir sınırı): bunun üstünde gazdayken yukarı vites.</summary>
        public double UpshiftRpm = 0.93;
        /// <summary>Bunun altına düşünce aşağı vites (anında; hız kaybı yok).</summary>
        public double DownshiftRpm = 0.45;
        /// <summary>1. viteste kalkışta debriyaj kaydırma: tork en az bu devirdeymiş gibi.</summary>
        public double LaunchRpm = 0.55;
        /// <summary>Geçiş sırasında motor kuvveti oranı (0 = tam kesik).</summary>
        public double CutFactor = 0.0;
        /// <summary>Gaz basılıyken aşağı vites eşiği (yavaş, uzun vitesli araç geçişte hız kaybedince salınmasın).</summary>
        public double DownshiftRpmOnThrottle = 0.30;
        /// <summary>Yukarı geçiş bitince gaz basılıyken bu süre (sn) aşağı vites atılmaz.</summary>
        public double DownshiftHold = 1.0;
        /// <summary>Rölanti, gösterge ve ses için normalize devir tabanı.</summary>
        public double IdleRpm = 0.14;

        public double Spread => Math.Log(FirstGearTop) / Math.Log(1.0 / Gears);
        public double GearTop(int gear) => Math.Pow((double)Math.Max(1, Math.Min(gear, Gears)) / Gears, Spread);

        public GearboxSpec Clone() => (GearboxSpec)MemberwiseClone();
    }

    /// <summary>
    /// Otomatik vites kutusu (saf hesap; fizik aracı her adımda <see cref="Step"/> çağırır ve dönen çarpanla motor kuvvetini
    /// ölçekler). Devir yükselince güç kesilerek yukarı vites atar; devir düşünce anında aşağı iner. Tork eğrisi orta devirde
    /// tepe yapar; vites bandı ortalaması ≈ 1 olduğundan vitessiz araçla genel performans yakın kalır, fark geçişlerdeki
    /// kesintiden ve devir hissinden gelir.
    /// </summary>
    public sealed class Gearbox
    {
        public GearboxSpec Spec { get; }
        public int Gear { get; private set; } = 1;
        /// <summary>Normalize devir (rölanti … 1 = devir sınırı); ses ve gösterge içindir.</summary>
        public double Rpm { get; private set; }
        public bool Shifting => _shiftLeft > 0;
        public int UpshiftCount { get; private set; }
        /// <summary>(eski vites, yeni vites); yukarı geçişte kesinti bitince, aşağı geçişte hemen.</summary>
        public event Action<int, int> Shifted;

        double _shiftLeft, _shiftTotal, _rpmFrom, _hold;
        int _target;

        public Gearbox(GearboxSpec spec)
        {
            Spec = spec ?? throw new ArgumentNullException(nameof(spec));
            Reset();
        }

        public void Reset()
        {
            Gear = 1; _target = 1; _shiftLeft = 0; _shiftTotal = 0; _hold = 0; UpshiftCount = 0; Rpm = Spec.IdleRpm;
        }

        /// <summary>Tork eğrisi (normalize devre göre): düşük devirde 0,80, orta devirde ≈ 1,12, devir sınırında ≈ 0,9.</summary>
        public static double TorqueShape(double rpm)
        {
            double t = Clamp01((rpm - 0.15) / 0.95);
            return 0.80 + 0.32 * Math.Sin(Math.PI * t);
        }

        /// <summary>Verilen viteste hızın (azami hıza oranı) karşılığı ham devir (1 = devir sınırı).</summary>
        public double RawRpm(int gear, double speedFrac) => Math.Max(0, speedFrac) / Spec.GearTop(gear);

        /// <summary>
        /// Bir fizik adımı. <paramref name="speedFrac"/> = çekiş tekerlerinin hızı / azami hız; <paramref name="shiftTimeScale"/>
        /// geçiş süresinin çarpanı (güçlü araç daha kısa). Dönen değer motor kuvvetinin çarpanıdır (gaz yokken 0).
        /// </summary>
        public double Step(double speedFrac, bool throttle, double dt, double shiftTimeScale = 1.0)
        {
            speedFrac = Math.Max(0, speedFrac);
            if (_hold > 0) _hold -= dt;
            if (_shiftLeft > 0)
            {
                _shiftLeft -= dt;
                double k = 1 - Math.Max(0, _shiftLeft) / Math.Max(_shiftTotal, 1e-6);
                Rpm = _rpmFrom + (DisplayRpm(_target, speedFrac, throttle) - _rpmFrom) * k;
                if (_shiftLeft > 0) return throttle ? Spec.CutFactor : 0;
                int from = Gear;
                Gear = _target;
                _hold = Spec.DownshiftHold;
                Shifted?.Invoke(from, Gear);
            }

            if (throttle && Gear < Spec.Gears && RawRpm(Gear, speedFrac) >= Spec.UpshiftRpm)
            {
                _target = Gear + 1;
                _shiftTotal = _shiftLeft = Math.Max(0.02, Spec.ShiftTime * shiftTimeScale);
                _rpmFrom = DisplayRpm(Gear, speedFrac, throttle);
                Rpm = _rpmFrom;
                UpshiftCount++;
                return Spec.CutFactor;
            }

            double down = throttle ? Spec.DownshiftRpmOnThrottle : Spec.DownshiftRpm;
            while (Gear > 1 && !(throttle && _hold > 0) && RawRpm(Gear, speedFrac) < down)
            {
                int from = Gear;
                Gear--;
                _target = Gear;
                Shifted?.Invoke(from, Gear);
            }

            Rpm = DisplayRpm(Gear, speedFrac, throttle);
            if (!throttle) return 0;
            return TorqueShape(Math.Min(EffectiveRpm(Gear, speedFrac, true), 1.0));
        }

        double EffectiveRpm(int gear, double speedFrac, bool throttle)
        {
            double raw = RawRpm(gear, speedFrac);
            return gear == 1 && throttle ? Math.Max(raw, Spec.LaunchRpm) : raw;
        }

        double DisplayRpm(int gear, double speedFrac, bool throttle) =>
            Spec.IdleRpm + (1 - Spec.IdleRpm) * Clamp01(EffectiveRpm(gear, speedFrac, throttle));

        static double Clamp01(double x) => x < 0 ? 0 : x > 1 ? 1 : x;
    }
}
