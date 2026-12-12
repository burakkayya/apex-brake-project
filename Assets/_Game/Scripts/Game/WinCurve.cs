using System;
using System.Collections.Generic;
using System.Linq;

namespace ApexBrake.Game
{
    /// <summary>
    /// Bölüm başına kazanma ve oyun dışı olasılığının güce lojistik uyumu (en büyük olabilirlik, küçük L2 düzenlileştirme;
    /// ayrıştırılabilir veride de sonlu kalır). Sample kazanma/oyun dışını eğriden, kazanılamayan yarışın sıra, mesafe ve süresini
    /// güce en yakın gözlemlerden çeker. Ölçülen aralık dışındaki güç için istisna.
    /// </summary>
    public sealed class WinCurve
    {
        readonly double _wa, _wb, _oa, _ob;
        readonly List<(int power, RaceResult r)> _rows;
        public int MinPower { get; }
        public int MaxPower { get; }
        public double WinSlope => _wb;
        public double WinOffset => _wa;

        WinCurve(List<(int, RaceResult)> rows, double wa, double wb, double oa, double ob)
        {
            _rows = rows; _wa = wa; _wb = wb; _oa = oa; _ob = ob;
            MinPower = rows.Min(x => x.Item1); MaxPower = rows.Max(x => x.Item1);
        }

        public static WinCurve Fit(IReadOnlyList<(int power, RaceResult r)> rows)
        {
            if (rows == null || rows.Count == 0) throw new ArgumentException("satır yok");
            var list = rows.ToList();
            var xs = list.Select(x => (double)x.power).ToArray();
            var win = list.Select(x => !x.r.Out && x.r.Rank == 1 ? 1.0 : 0.0).ToArray();
            var outs = list.Select(x => x.r.Out ? 1.0 : 0.0).ToArray();
            var (wa, wb) = Logistic(xs, win);
            var (oa, ob) = Logistic(xs, outs);
            return new WinCurve(list, wa, wb, oa, ob);
        }

        /// <summary>p(x) = 1 / (1 + e^-(a + b·x)); Newton yöntemi, x ölçeklenerek.</summary>
        public static (double a, double b) Logistic(double[] x, double[] y, double lambda = 0.05)
        {
            double mean = x.Average(), sd = Math.Sqrt(x.Select(v => (v - mean) * (v - mean)).Average());
            if (sd < 1e-9) sd = 1;
            double a = 0, b = 0;
            for (int it = 0; it < 100; it++)
            {
                double ga = 0, gb = 0, haa = lambda, hab = 0, hbb = lambda;
                for (int i = 0; i < x.Length; i++)
                {
                    double z = (x[i] - mean) / sd;
                    double p = 1 / (1 + Math.Exp(-(a + b * z)));
                    double w = p * (1 - p);
                    ga += y[i] - p; gb += (y[i] - p) * z;
                    haa += w; hab += w * z; hbb += w * z * z;
                }
                ga -= lambda * a; gb -= lambda * b;
                double det = haa * hbb - hab * hab;
                if (Math.Abs(det) < 1e-12) break;
                double da = (hbb * ga - hab * gb) / det, db = (haa * gb - hab * ga) / det;
                a += da; b += db;
                if (Math.Abs(da) + Math.Abs(db) < 1e-9) break;
            }
            // ölçeklenmiş uzaydan geri: a + b·(x−m)/sd
            return (a - b * mean / sd, b / sd);
        }

        static double Sig(double z) => 1 / (1 + Math.Exp(-z));
        public double WinProb(int power) => Sig(_wa + _wb * power);
        public double OutProb(int power) => Sig(_oa + _ob * power);

        public RaceResult Sample(int power, Random rng)
        {
            if (power < MinPower || power > MaxPower) throw new ArgumentOutOfRangeException(nameof(power), $"{power} ölçülen aralık dışında ({MinPower}..{MaxPower})");
            return SampleClamped(power, rng);
        }

        /// <summary>Aralık dışındaki gücü en yakın uca kırparak örnekler (kampanya modeli aralık dışını ayrıca bildirir).</summary>
        public RaceResult SampleClamped(int power, Random rng)
        {
            int p = Math.Max(MinPower, Math.Min(MaxPower, power));
            double w = WinProb(p), o = Math.Min(OutProb(p), 1 - w);
            double u = rng.NextDouble();
            if (u < w) return new RaceResult(1, false, 1.0, Nearest(p, x => !x.Out && x.Rank == 1, rng, x => x).TimeSeconds);
            if (u < w + o) return Nearest(p, x => x.Out, rng, x => x);
            return Nearest(p, x => !x.Out && x.Rank > 1, rng, x => x);
        }

        RaceResult Nearest(int p, Func<RaceResult, bool> kind, Random rng, Func<RaceResult, RaceResult> map)
        {
            var cand = _rows.Where(x => kind(x.r)).ToList();
            if (cand.Count == 0) cand = _rows;
            int best = cand.Min(x => Math.Abs(x.power - p));
            var near = cand.Where(x => Math.Abs(x.power - p) == best).ToList();
            var pick = near[rng.Next(near.Count)].r;
            if (!pick.Out && pick.Rank > 1) return new RaceResult(pick.Rank, false, 1.0, pick.TimeSeconds);
            return map(pick);
        }
    }
}
