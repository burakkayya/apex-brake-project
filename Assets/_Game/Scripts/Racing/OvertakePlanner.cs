using System;

namespace ApexBrake.Racing
{
    /// <summary>Planlayıcının gördüğü araç: pist üzerindeki mesafe, yanal konum (+ sağ), ileri hız. Active = yarışta (oyun dışı/bitmiş değil).</summary>
    public struct TrafficCar
    {
        public float Distance, Lateral, Speed;
        public bool Active;
    }

    /// <summary>
    /// Sollama (Faz 2b kuralı, girdiler artık gerçek araçların mesafe/yanal konum/hızı): önde, izlediği çizgiye yakın ve ondan
    /// belirgin yavaş bir araç varsa ve yanında yer varsa hedef çizgi o aracın yanına kayar; yer yoksa arkada kalınır.
    /// Hedef en az <see cref="Hold"/> sn değişmez ve hiçbir zaman yol kenarına <see cref="EdgeMargin"/>'dan yakın olmaz.
    /// Oyuncu ve botlar için aynıdır. Yalnızca izlenecek çizgiyi seçer; aracı hareket ettiren direksiyon ve fiziktir.
    /// Saf mantık (Unity'siz): EditMode'da test edilir.
    /// </summary>
    public sealed class OvertakePlanner
    {
        public const float DefaultEdgeMargin = 1.3f;
        public const float DefaultHold = 0.5f;

        public float Look = 40f;            // m; öndeki araca bakış (gerçek tutunmada yana geçiş daha uzun sürer)
        public float CarLength = 4.5f;
        public float CarWidth = 2f;
        public float Gap = 0.8f;            // m; geçerken yanal boşluk
        public float MinSpeedDiff = 1.5f;   // m/s; "belirgin yavaş"
        public float Hold = DefaultHold;
        public float EdgeMargin = DefaultEdgeMargin;
        public float NearWindow = 10f;      // m; geçiş çizgisinde bu kadar yakın araç varsa yer yok
        public float DefendMin = 6f, DefendMax = 15f;   // m; arkadaki bu aralıktaysa savunulur (daha yakınsa yanında demektir)
        public float DefendShift = 2.5f;    // m; savunmada ev çizgisinden en çok kayma
        public float DefendMaxClosing = 3f; // m/s; takipçi bundan hızlı yaklaşıyorsa savunma yok

        /// <summary>Araç başına saldırganlık (0..1; 0,5 = varsayılan davranış): yüksek olan daha küçük hız farkıyla ve dar boşlukta sollar.</summary>
        public readonly float[] Aggression;
        /// <summary>Araç başına pozisyon savunur mu (arkadan gelen araca çizgisini kapatır; yalnızca düzlükte).</summary>
        public readonly bool[] Defends;

        struct State { public bool Overtaking, Defending; public int Blocker; public float Target; public float HoldTimer; public int Count, DefendCount; }
        State[] _s;

        public OvertakePlanner(int count)
        {
            int n = Math.Max(0, count);
            _s = new State[n];
            Aggression = new float[n];
            Defends = new bool[n];
            for (int i = 0; i < n; i++) Aggression[i] = 0.5f;
            Reset();
        }

        /// <summary>Rüzgar arkası aralığı (m) ve hizası.</summary>
        public const float DraftMin = 3f, DraftMax = 25f, DraftLateral = 1.6f;

        /// <summary>
        /// <paramref name="i"/> numaralı aracın rüzgar arkası oranı (0..1): önündeki <see cref="DraftMin"/>–<see cref="DraftMax"/> m
        /// aralıkta ve <see cref="DraftLateral"/> m hizada en yakın araca göre; yakın olan daha güçlü.
        /// </summary>
        public static float DraftFor(int i, TrafficCar[] cars)
        {
            if (!cars[i].Active) return 0f;
            float best = 0f;
            for (int j = 0; j < cars.Length; j++)
            {
                if (j == i || !cars[j].Active) continue;
                float dd = cars[j].Distance - cars[i].Distance;
                if (dd < DraftMin || dd > DraftMax || Math.Abs(cars[j].Lateral - cars[i].Lateral) > DraftLateral) continue;
                float k = (DraftMax - dd) / (DraftMax - DraftMin);
                if (k > best) best = k;
            }
            return best;
        }

        public bool IsDefending(int i) => i >= 0 && i < _s.Length && _s[i].Defending;
        /// <summary>Bu yarışta başlatılan savunma sayısı.</summary>
        public int DefendCount(int i) => i >= 0 && i < _s.Length ? _s[i].DefendCount : 0;
        float MinDiff(int i) => MinSpeedDiff * (1.5f - Aggression[i]);
        float GapFor(int i) => Gap * (1.2f - 0.4f * Aggression[i]);

        public void Reset()
        {
            for (int i = 0; i < _s.Length; i++) _s[i] = new State { Blocker = -1 };
        }

        public bool IsOvertaking(int i) => i >= 0 && i < _s.Length && _s[i].Overtaking;
        /// <summary>Bu yarışta başlatılan sollama sayısı.</summary>
        public int OvertakeCount(int i) => i >= 0 && i < _s.Length ? _s[i].Count : 0;

        /// <summary>
        /// <paramref name="i"/> numaralı aracın izleyeceği çizgi. <paramref name="home"/>: ev çizgisi; <paramref name="halfWidth"/>:
        /// önündeki yolun (banket hariç) en dar yarı genişliği. Her fizik adımında bir kez çağrılır.
        /// </summary>
        public float Plan(int i, float home, float halfWidth, TrafficCar[] cars, float dt, bool canDefend = false)
        {
            ref var me = ref _s[i];
            float limit = Math.Max(0f, halfWidth - EdgeMargin);
            if (!cars[i].Active)
            {
                me.Overtaking = false; me.Defending = false; me.Blocker = -1; me.HoldTimer = 0f;
                return home;
            }
            if (me.HoldTimer > 0f) me.HoldTimer -= dt;

            if (me.Overtaking)
            {
                if (me.HoldTimer > 0f) return Clamp(me.Target, limit);
                int b = me.Blocker;
                var bc = cars[b];
                float ahead = bc.Distance - cars[i].Distance;
                bool passed = !bc.Active || -ahead >= CarLength + 2f;
                bool gaveUp = !passed && ahead >= CarLength && !IsBlocker(i, b, home, cars);
                if (passed || gaveUp || Math.Abs(me.Target) > limit + 1e-4f && !TryPickSide(i, b, home, limit, cars, out _))
                {
                    me.Overtaking = false; me.Blocker = -1; me.HoldTimer = Hold;
                    return home;
                }
                // Seçilen yan yoldan taştıysa ya da başka bir araçla doldu ise yeniden seç; yer yoksa sürdür.
                if (!CandidateValid(i, b, me.Target, limit, cars) && TryPickSide(i, b, home, limit, cars, out float t)
                    && Math.Abs(t - me.Target) > 1e-3f)
                {
                    me.Target = t; me.HoldTimer = Hold;
                }
                return Clamp(me.Target, limit);
            }

            if (me.HoldTimer <= 0f)
            {
                int b = FindBlocker(i, home, cars);
                if (b >= 0 && TryPickSide(i, b, home, limit, cars, out float t))
                {
                    me.Overtaking = true; me.Defending = false; me.Blocker = b; me.Target = t; me.HoldTimer = Hold; me.Count++;
                    return t;
                }
            }
            return Defend(i, home, limit, cars, canDefend);
        }

        /// <summary>
        /// Savunma: arkasında <see cref="DefendMin"/>–<see cref="DefendMax"/> m'de, en az onun kadar hızlı bir araç varsa çizgi o aracın
        /// yanal konumuna doğru (en çok <see cref="DefendShift"/>) kayar. Yalnızca düzlükte (canDefend) ve hedef çizgi boşsa; araç
        /// yanına geldiyse (DefendMin'den yakın) savunma bırakılır — kimse kimseyi yoldan itmez.
        /// </summary>
        float Defend(int i, float home, float limit, TrafficCar[] cars, bool canDefend)
        {
            ref var me = ref _s[i];
            int f = canDefend && Defends[i] ? FindFollower(i, cars) : -1;
            if (f < 0)
            {
                if (me.Defending) { me.Defending = false; me.HoldTimer = Hold; }
                return home;
            }
            float t = Clamp(home + Math.Max(-DefendShift, Math.Min(DefendShift, cars[f].Lateral - home)), limit);
            if (!CandidateValid(i, f, t, limit, cars)) { me.Defending = false; return home; }
            if (!me.Defending) { me.Defending = true; me.DefendCount++; }
            me.Target = t;
            return t;
        }

        int FindFollower(int i, TrafficCar[] cars)
        {
            int best = -1; float bestD = float.MaxValue;
            for (int j = 0; j < cars.Length; j++)
            {
                if (j == i || !cars[j].Active) continue;
                float behind = cars[i].Distance - cars[j].Distance;
                if (behind < DefendMin || behind > DefendMax || cars[j].Speed < cars[i].Speed - 0.5f) continue;
                // Yalnızca hemen arkadaki (rüzgar arkasındaki) ve fazla hızlı olmayan araca karşı: çok hızlı gelen ya da
                // sollamak için yana açılmış araca yol kesilmez (çarpışma olmasın).
                if (cars[j].Speed - cars[i].Speed > DefendMaxClosing || Math.Abs(cars[j].Lateral - cars[i].Lateral) > CarWidth + 1f) continue;
                if (behind < bestD) { bestD = behind; best = j; }
            }
            return best;
        }

        static float Clamp(float v, float limit) => v < -limit ? -limit : (v > limit ? limit : v);

        bool IsBlocker(int i, int j, float home, TrafficCar[] cars)
        {
            if (j == i || !cars[j].Active) return false;
            var me = cars[i]; var o = cars[j];
            float dD = o.Distance - me.Distance;
            return dD > 0f && dD <= Look
                && Math.Abs(o.Lateral - home) < CarWidth + 0.4f
                && o.Speed < me.Speed - MinDiff(i);
        }

        int FindBlocker(int i, float home, TrafficCar[] cars)
        {
            int best = -1; float bestD = float.MaxValue;
            for (int j = 0; j < cars.Length; j++)
            {
                if (!IsBlocker(i, j, home, cars)) continue;
                float dD = cars[j].Distance - cars[i].Distance;
                if (dD < bestD) { bestD = dD; best = j; }
            }
            return best;
        }

        bool TryPickSide(int i, int blocker, float home, float limit, TrafficCar[] cars, out float target)
        {
            float bl = cars[blocker].Lateral;
            float off = CarWidth + GapFor(i);
            float left = bl - off, right = bl + off;
            bool lv = CandidateValid(i, blocker, left, limit, cars), rv = CandidateValid(i, blocker, right, limit, cars);
            if (lv && rv) target = Math.Abs(left - home) <= Math.Abs(right - home) ? left : right;
            else if (lv) target = left;
            else if (rv) target = right;
            else { target = home; return false; }
            return true;
        }

        bool CandidateValid(int i, int blocker, float cand, float limit, TrafficCar[] cars)
        {
            if (Math.Abs(cand) > limit + 1e-4f) return false;
            var me = cars[i];
            for (int j = 0; j < cars.Length; j++)
            {
                if (j == i || j == blocker || !cars[j].Active) continue;
                var o = cars[j];
                bool near = Math.Abs(o.Distance - me.Distance) < NearWindow
                    || (blocker >= 0 && Math.Abs(o.Distance - cars[blocker].Distance) < NearWindow);
                if (near && Math.Abs(o.Lateral - cand) < CarWidth) return false;
            }
            return true;
        }
    }
}
