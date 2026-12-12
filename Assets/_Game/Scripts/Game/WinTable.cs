using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text;

namespace ApexBrake.Game
{
    /// <summary>
    /// Kazanma tablosu: gerçek fizik yarışlarıyla ölçülmüş (bölüm, güç) → yarış sonucu satırları. Güç = oyuncunun İvme + Hız +
    /// Lastik seviyeleri toplamı (ölçümde üçe eşit dağıtılır). CSV: ilk satır "#RivalLevel=…", sonra "level,power,profile,rank,out,dist,time".
    /// </summary>
    public sealed class WinTable
    {
        public const string Typical = "typical", Good = "good";
        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;

        public int[] RivalLevel { get; }
        readonly Dictionary<(int level, string profile), List<(int power, RaceResult r)>> _rows = new Dictionary<(int, string), List<(int, RaceResult)>>();

        public WinTable(int[] rivalLevel) { RivalLevel = (int[])rivalLevel.Clone(); }

        public void Add(int level, int power, RaceResult r, string profile = Typical)
        {
            if (!_rows.TryGetValue((level, profile), out var list)) _rows[(level, profile)] = list = new List<(int, RaceResult)>();
            list.Add((power, r));
        }

        public IReadOnlyList<(int power, RaceResult r)> Rows(int level, string profile = Typical) =>
            _rows.TryGetValue((level, profile), out var l) ? l : (IReadOnlyList<(int, RaceResult)>)Array.Empty<(int, RaceResult)>();

        public int Count(int level, int power, string profile = Typical) => Rows(level, profile).Count(x => x.power == power);

        public (int min, int max) PowerRange(int level, string profile = Typical)
        {
            var rows = Rows(level, profile);
            if (rows.Count == 0) return (0, -1);
            return (rows.Min(x => x.power), rows.Max(x => x.power));
        }

        public static string Header(int[] rivalLevel) => "#RivalLevel=" + string.Join(",", rivalLevel.Select(v => v.ToString(Inv)));

        public static string Row(int level, int power, string profile, RaceResult r) =>
            string.Join(",", level.ToString(Inv), power.ToString(Inv), profile, r.Rank.ToString(Inv), r.Out ? "1" : "0",
                r.DistanceFraction.ToString("0.0000", Inv), r.TimeSeconds.ToString("0.00", Inv));

        public string ToCsv()
        {
            var b = new StringBuilder();
            b.AppendLine(Header(RivalLevel));
            b.AppendLine("level,power,profile,rank,out,dist,time");
            foreach (var kv in _rows.OrderBy(k => k.Key.level).ThenBy(k => k.Key.profile))
                foreach (var (p, r) in kv.Value) b.AppendLine(Row(kv.Key.level, p, kv.Key.profile, r));
            return b.ToString();
        }

        /// <summary>CSV'den okur; yarım kalmış son satır (eksik sütun) yok sayılır.</summary>
        public static WinTable FromCsv(string csv)
        {
            var lines = csv.Replace("\r", "").Split('\n');
            if (lines.Length == 0 || !lines[0].StartsWith("#RivalLevel=")) throw new FormatException("başlık yok");
            var rl = lines[0].Substring("#RivalLevel=".Length).Split(',').Select(x => int.Parse(x, Inv)).ToArray();
            var t = new WinTable(rl);
            foreach (var line in lines.Skip(1))
            {
                if (string.IsNullOrWhiteSpace(line) || line.StartsWith("level,")) continue;
                var c = line.Split(',');
                if (c.Length < 7) continue;
                try
                {
                    t.Add(int.Parse(c[0], Inv), int.Parse(c[1], Inv),
                        new RaceResult(int.Parse(c[3], Inv), c[4] == "1", double.Parse(c[5], Inv), float.Parse(c[6], Inv)), c[2]);
                }
                catch (FormatException) { }
            }
            return t;
        }

        /// <summary>Ölçüm ızgarası: bölüm L için 3·RivalLevel[L] − 18 … + 24, adım 6 (0'ın altı 0'a kırpılır, tekrarlar atılır).</summary>
        public static IEnumerable<int> GridPowers(int[] rivalLevel, int level)
        {
            int c = 3 * rivalLevel[level - 1];
            var set = new SortedSet<int>();
            for (int p = c - 18; p <= c + 24; p += 6) set.Add(Math.Max(0, p));
            return set;
        }

        /// <summary>Gücü üç istatistiğe en çok 1 farkla dağıtır (fazlası sırayla İvme, Hız, Lastik'e).</summary>
        public static (int accel, int speed, int tire) Split(int power)
        {
            int b = power / 3, r = power % 3;
            return (b + (r > 0 ? 1 : 0), b + (r > 1 ? 1 : 0), b);
        }
    }
}
