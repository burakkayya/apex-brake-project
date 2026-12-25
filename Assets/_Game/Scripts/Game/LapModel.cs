using System;
using System.Collections.Generic;

namespace ApexBrake.Game
{
    /// <summary>
    /// Pistin kusursuz sürücü süresi: arabayı nokta sayan, virajda tutunma sınırına kadar hızlanan, en geç noktada frenleyen hesap. Yalnız hedef
    /// süreleri ve madalyaları kurar; yarıştaki hiçbir arabaya dokunmaz. Sayılar VehicleConfig_Default ile aynıdır.
    /// </summary>
    public static class LapModel
    {
        const double Mass = 1000, Engine = 9000, Top = 56, Drag = 0.42, Rolling = 0.12, Corner = 10.5, Brake = 10.5, Launch = 9.0, Start = 10;
        const double Recover = 0.35, Capacity = 160000, Release = 80000, ShiftLoss = 0.94;
        /// <summary>Frenin aldığı enerjinin depoya girebilecek en büyük payı.</summary>
        public const double MaxRecover = 0.9;

        public static (double Time, double TopSpeed) Run(IReadOnlyList<string> pieces, PhysicsFactors f, double grip)
        {
            double total = 0; foreach (var p in pieces) total += PieceIds.Shape(p).Length;
            int n = (int)total; var izin = new double[n + 1]; double top = Top * f.TopSpeed, tut = f.Tire * grip; int k = 0; double son = PieceIds.Shape(pieces[0]).Length;
            for (int i = 0; i <= n; i++)
            {
                while (i > son && k < pieces.Count - 1) son += PieceIds.Shape(pieces[++k]).Length;
                var s = PieceIds.Shape(pieces[k]); izin[i] = s.Kind == ShapeKind.Corner ? Math.Sqrt(Corner * tut * (s.Radius + 2.0)) : top * 1.1;
            }
            for (int i = n - 1; i >= 0; i--) izin[i] = Math.Min(izin[i], Math.Sqrt(izin[i + 1] * izin[i + 1] + 2 * Brake * tut));   // fren mesafesi
            double v = 0.5, t = 0, e = 0, enHizli = 0, depo = Capacity * f.Energy;
            for (int i = (int)Start; i < n; i++)
            {
                double x = Math.Min(1, v / top), guc = Engine * f.Engine * (1 - x * x) * ShiftLoss, ek = e > 0 ? Math.Min(Release, e * v) / Math.Max(12, v) : 0;
                double a = Math.Min((guc + ek) / Mass, Launch * tut) - Drag * v * v / Mass - Rolling, yeni = Math.Sqrt(Math.Max(0.25, v * v + 2 * a));
                if (yeni > izin[i + 1]) { double once = v * v; yeni = izin[i + 1]; e = Math.Min(depo, e + Math.Min(MaxRecover, Recover * f.Energy) * 0.5 * Mass * Math.Max(0, once - yeni * yeni)); }
                else e = Math.Max(0, e - ek);
                t += 2.0 / (v + yeni); v = yeni; enHizli = Math.Max(enHizli, v);
            }
            return (t, enHizli);
        }
    }
}
