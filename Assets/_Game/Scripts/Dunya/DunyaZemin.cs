using System.Collections.Generic;
using UnityEngine;
using ApexBrake.Game;
using ApexBrake.Racing;
using ApexBrake.Track;

namespace ApexBrake.Dunya
{
    /// <summary>Üçgen biriktirici: düz yüzlü, yüz rengi olan parçaları mesh'e çevirir.</summary>
    public sealed class DunyaOrgu
    {
        DunyaKose[] _v = new DunyaKose[4096];
        int _n;
        public int KoseSayisi => _n;

        /// <summary>Üçgen; renk doğrusal, sınıf ışık sınıfıdır. <paramref name="yukari"/> ise yüz yukarı bakacak şekilde sarılır.</summary>
        public void Uc(Vector3 a, Vector3 b, Vector3 c, Color k, byte sinif = 0, bool yukari = true)
        {
            var n = Vector3.Cross(b - a, c - a);
            float u = n.magnitude;
            if (u < 1e-9f) return;
            if (yukari && n.y < 0f) { n = -n; (b, c) = (c, b); }
            n *= 127f / u;
            if (_n + 3 > _v.Length) System.Array.Resize(ref _v, _v.Length * 2);
            var r = new Color32(B(k.r), B(k.g), B(k.b), sinif);
            for (int i = 0; i < 3; i++)
                _v[_n++] = new DunyaKose { Konum = i == 0 ? a : i == 1 ? b : c, Nx = (sbyte)n.x, Ny = (sbyte)n.y, Nz = (sbyte)n.z, Golge = 127, Renk = r };
        }

        public void Dort(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Color k, byte sinif = 0, bool yukari = true)
        {
            Uc(a, c, b, k, sinif, yukari);
            Uc(b, c, d, k, sinif, yukari);
        }

        static byte B(float x) => (byte)Mathf.Clamp(Mathf.RoundToInt(Mathf.LinearToGammaSpace(Mathf.Clamp01(x)) * 255f), 0, 255);

        public Mesh Bitir(string ad)
        {
            if (_n == 0) return null;
            var ix = new int[_n];
            for (int i = 0; i < _n; i++) ix[i] = i;
            var m = DunyaKose.Kur(ad, _v, _n, ix, _n, false);
            _n = 0;
            return m;
        }
    }

    /// <summary>
    /// Bölümün zemini: yol şeridi, bordür, çizgiler, çevre arazisi, ova ya da deniz. Biçim ve renk kuralları onaylanan stüdyo
    /// sahnesiyle aynıdır (ArtSource/tools/studio/oyun.html world). Yol yüksekliği fizik yolundan gelir; fizik değişmez.
    /// </summary>
    public sealed class DunyaZemin
    {
        public struct Dugum { public float X, Z, Sx, Sz, Hw, Egri; public int Tur; public float U; }   // Sx,Sz: yatay sağ yön

        public readonly TrackPath Yol;
        public readonly DunyaBolum B;
        public readonly DunyaYol Yuzey;
        readonly List<Dugum> _d = new List<Dugum>();          // s = -On .. Uzunluk+Son, 1 m
        readonly Dictionary<long, List<int>> _hash = new Dictionary<long, List<int>>();
        readonly System.Random _r = new System.Random(7);
        readonly float _on, _toplam, _son;
        readonly PieceShape[] _parca; readonly float[] _parcaBas;

        public float S0 => -_on;
        public float S1 => _toplam + _son - 2f;
        public float Toplam => _toplam;

        public DunyaZemin(TrackPath yol, IReadOnlyList<string> parcalar, DunyaBolum b)
        {
            Yol = yol; B = b; Yuzey = DunyaYol.Al(b.Dunya); _on = b.On; _son = b.Son; _toplam = yol.TotalLength;
            _parca = new PieceShape[parcalar.Count]; _parcaBas = new float[parcalar.Count + 1];
            for (int i = 0; i < parcalar.Count; i++) { _parca[i] = PieceIds.Shape(parcalar[i]); _parcaBas[i + 1] = _parcaBas[i] + _parca[i].Length; }
            int n = Mathf.FloorToInt(_on + _toplam + _son);
            for (int i = 0; i <= n; i++)
            {
                float s = i - _on; var p = Nokta(s, 0f); var r = Sag(s);
                var q = new Dugum { X = p.x, Z = p.z, Sx = r.x, Sz = r.z, Hw = s < 0f || s > _toplam ? Yari : yol.HalfWidthAt(s) };
                Parca(s, out q.Tur, out q.U);
                q.Egri = s < 0f || s > _toplam ? 0f : yol.CurvatureAt(s);
                _d.Add(q);
            }
            // eğrilik: 8 m pencere (sola dönüş +, stüdyodaki gibi)
            var e = new float[_d.Count];
            for (int i = 0; i < e.Length; i++) { float t = 0f; int c = 0; for (int j = -4; j <= 4; j++) if (i + j >= 0 && i + j < e.Length) { t += _d[i + j].Egri; c++; } e[i] = -t / c; }
            for (int i = 0; i < e.Length; i++) { var q = _d[i]; q.Egri = e[i]; _d[i] = q; long k = Hucre(q.X, q.Z); if (!_hash.TryGetValue(k, out var l)) _hash[k] = l = new List<int>(); l.Add(i); }
        }

        // ---- pist sorguları ----------------------------------------------------------

        void Parca(float s, out int tur, out float u)
        {
            tur = 0; u = 0f;
            if (s < 0f || s >= _parcaBas[_parca.Length]) return;
            int lo = 0; while (lo < _parca.Length - 1 && _parcaBas[lo + 1] <= s) lo++;
            tur = (int)_parca[lo].Kind; u = s - _parcaBas[lo];
        }

        Vector3 Sag(float s) => Yol.RightAt(Mathf.Clamp(s, 0f, _toplam));

        /// <summary>Yol yüzeyindeki nokta; başlangıçtan önce ve bitişten sonra düz devam eder. yan: + sağ.</summary>
        public Vector3 Nokta(float s, float yan)
        {
            float c = Mathf.Clamp(s, 0f, _toplam);
            var p = Yol.PointAt(c, yan);
            if (s != c) { var f = Yol.ForwardAt(c); f.y = 0f; p += f.normalized * (s - c); }
            return p;
        }

        Vector3 Nokta(float s, float yan, float y) { var p = Nokta(s, yan); p.y = y; return p; }

        public Dugum At(float s) => _d[Mathf.Clamp(Mathf.FloorToInt(s + _on), 0, _d.Count - 1)];

        static long Hucre(float x, float z) => ((long)Mathf.FloorToInt(x / 8f) << 32) ^ (uint)Mathf.FloorToInt(z / 8f);

        public struct Yakin { public float D, L, S, Hw; }

        /// <summary>En yakın yol noktası (en çok yaklaşık 64 m): D uzaklık, L yan (+ sağ).</summary>
        public Yakin EnYakin(float x, float z)
        {
            int cx = Mathf.FloorToInt(x / 8f), cz = Mathf.FloorToInt(z / 8f), b = -1; float bd = 1e9f;
            for (int r = 0; r < 9; r++)
            {
                for (int i = -r; i <= r; i++)
                    for (int j = -r; j <= r; j++)
                    {
                        if (Mathf.Max(Mathf.Abs(i), Mathf.Abs(j)) != r) continue;
                        if (!_hash.TryGetValue(((long)(cx + i) << 32) ^ (uint)(cz + j), out var l)) continue;
                        foreach (int k in l) { float dx = _d[k].X - x, dz = _d[k].Z - z, d = dx * dx + dz * dz; if (d < bd) { bd = d; b = k; } }
                    }
                if (b >= 0 && bd <= r * 8f * r * 8f) break;
            }
            if (b < 0) return new Yakin { D = 99f, L = 99f, S = -1f, Hw = Yari };
            var q = _d[b];
            return new Yakin { D = Mathf.Sqrt(bd), L = (x - q.X) * q.Sx + (z - q.Z) * q.Sz, S = b - _on, Hw = q.Hw };
        }

        // ---- arazi (stüdyo koordinatı: x ters, z baştaki uzatma kadar ileri) ----------

        static float Ss(float a, float b, float x) { x = Mathf.Clamp01((x - a) / (b - a)); return x * x * (3f - 2f * x); }
        static float Dalga(float x, float z) => .5f * Mathf.Sin(x * .045f + 1.3f) * Mathf.Cos(z * .038f) + .3f * Mathf.Sin(x * .09f + z * .07f) + .2f * Mathf.Sin(z * .15f - x * .11f);
        float Nz(float x, float z, float k = 1f) => Dalga(-x * k, (z + _on) * k);
        float R() => (float)_r.NextDouble();
        float R(float a, float b) => a + (b - a) * (float)_r.NextDouble();

        public float ZeminY(float x, float z, Yakin n)
        {
            float d = n.D - Dis(n.Hw), y = -.55f + .45f * Ss(0f, 4f, d);
            y = Mathf.Lerp(y, B.TepeYuksekligi * (Nz(x, z) + .12f), Ss(B.Duz, B.Duz + 25f, d));
            bool deniz = n.L > 0f && B.Deniz && n.L < 98.5f;
            if (B.Rihtim && deniz) y -= Ss(12.6f, 14.2f, d) * 7f;
            else if (deniz) y -= .75f * Ss(5.6f, 7f, d) + Ss(8f, B.SuGenislik, d) * 3.6f;
            if (B.Deniz) y = n.D >= 98.5f ? -22f : Mathf.Lerp(y, -9f, Ss(58f, 72f, d));
            else if (B.Ova > -900f) y = n.D >= 98.5f ? B.Ova - .7f : Mathf.Lerp(y, B.Ova - .7f, Ss(50f, 70f, d));
            return y;
        }

        static Color Lin(int h) => new Color(((h >> 16) & 255) / 255f, ((h >> 8) & 255) / 255f, (h & 255) / 255f).linear;
        static Color Carp(Color c, float k) => new Color(c.r * k, c.g * k, c.b * k, 1f);

        public delegate void Ekle(Mesh m, int malzeme);   // 0 zemin, 1 zemin üstü çizgi, 2 ışıyan (neon), 3 eklenen ışık, 4 lastik izi, 5 yol yüzeyi

        public void Kur(Ekle ekle)
        {
            YolSeridi(ekle);
            YolDokusu(ekle);
            Cizgiler(ekle);
            if (Yuzey.Ham) Kaziklar(ekle);
            if (Yuzey.Ray) Raylar(ekle);
            if (B.Kaldirim) Kaldirim(ekle);
            if (B.Bicim) Bant(ekle);
            Arazi(ekle);
            if (!B.Deniz) Ova(ekle);
            if (B.NeonSerit) Neon(ekle);
            if (B.Isiklar.Length > 0) IsikHavuzu(ekle);
        }

        const float Dilim = 96f;
        /// <summary>Gevşek kenar şeridinin eni ve yolun yarı eni: fizikteki yolla aynı.</summary>
        const float Omuz = TrackPieceGeometry.ShoulderWidth, Yari = TrackPieceGeometry.LaneWidth * 2.5f;

        /// <summary>Gevşek kenarın dış çizgisi (orta çizgiden): daralan yolda kenar da incelir.</summary>
        static float Dis(float hw) => hw + TrackPieceGeometry.Shoulder(hw);

        /// <summary>Rampa boşluğu: yüzey yoktur.</summary>
        bool Bosluk(float s) { Parca(s, out int t, out float u); return t == (int)ShapeKind.Ramp && u > TrackPieceGeometry.RampTakeoffArc && u < TrackPieceGeometry.RampGapEndArc; }

        void YolSeridi(Ekle ekle)
        {
            var o = new DunyaOrgu(); Color kaba = Color.Lerp(B.Zemin1, B.Zemin2, .35f), rd = B.Yol, yan = Yuzey.Yan(B); byte yolS = (byte)(B.Islak ? 5 : 0); bool ham = Yuzey.Ham; var y = new YuzeyOrgu(); var cakil = Color.Lerp(kaba, Lin(0x9a9184), .5f);
            // kesit noktaları: 1,5 m aralık + rampa kenarları
            var S = new List<float>(); for (float s = S0; s < S1; s += 1.5f) S.Add(s);
            for (int i = 0; i < _parca.Length; i++) if (_parca[i].Kind == ShapeKind.Ramp)
            { float a = _parcaBas[i] + TrackPieceGeometry.RampTakeoffArc, b = _parcaBas[i] + TrackPieceGeometry.RampGapEndArc; S.RemoveAll(x => Mathf.Abs(x - a) < .5f || Mathf.Abs(x - b) < .5f); S.Add(a - .01f); S.Add(a + .02f); S.Add(b - .02f); S.Add(b + .01f); }
            S.Sort();
            var A = new Vector3[11]; var C = new Vector3[11]; float bas = S0;
            Kesit(S[0], A); YuzeyKesiti(y, S[0]);
            for (int k = 0; k + 1 < S.Count; k++)
            {
                float s = S[k], t = S[k + 1]; Kesit(t, C); YuzeyKesiti(y, t);
                bool bos0 = Bosluk(s), bos1 = Bosluk(t);
                if (!bos0 && !bos1)
                {
                    bool viraj = Mathf.Abs(At(s).Egri) > .012f;
                    y.Bagla();
                    for (int i = 0; i < 10; i++)
                    {
                        int u = i < 5 ? 4 - i : i - 5; if (u <= 1 || ham && u == 2) continue;      // yüzeyin kendisi: YuzeyKesiti
                        if (ham) { o.Dort(A[i], A[i + 1], C[i], C[i + 1], Carp(u == 3 ? yan : Color.Lerp(yan, kaba, .7f), .92f + .13f * R())); continue; }
                        Color c = u == 4 ? kaba : u == 3 ? cakil : u == 2 ? viraj ? (Mathf.FloorToInt((s + _on) / 3f) % 2 != 0 ? B.Kenar : B.Bordur) : rd : rd;
                        o.Dort(A[i], A[i + 1], C[i], C[i + 1], Carp(c, .93f + .12f * R()), u <= 2 ? yolS : (byte)0);
                    }
                }
                else if (bos0 != bos1)
                {
                    // rampanın kesik ucu: yüzeyden zemine inen duvar
                    var U = bos1 ? A : C;
                    for (int i = 0; i < 10; i++) o.Dort(U[i], U[i + 1], new Vector3(U[i].x, -.62f, U[i].z), new Vector3(U[i + 1].x, -.62f, U[i + 1].z), Carp(B.Kenar, .55f), 0, false);
                }
                (A, C) = (C, A);
                if (t - bas > Dilim || k + 2 == S.Count) { ekle(o.Bitir("YolKenari"), 0); ekle(y.Bitir("Yol"), 5); bas = t; if (k + 2 < S.Count) YuzeyKesiti(y, t); }
            }
        }

        void Kesit(float s, Vector3[] v)
        {
            float w = s < 0f || s > _toplam ? Yari : Yol.HalfWidthAt(s);
            for (int i = 0; i < 11; i++)
            {
                int o = Mathf.Abs(i - 5); float x = (o == 0 ? 0f : o == 1 ? w * .5f : o == 2 ? w : o == 3 ? w + .55f : o == 4 ? Dis(w) : Dis(w) + 5f) * (i < 5 ? -1f : 1f);
                v[i] = Nokta(s, x);
                if (o == 5) v[i].y = -.62f; else if (o >= 3) v[i].y += .04f;
                if (o == 4 && Yuzey.Ham) v[i].y += Yuzey.Yigin * (.35f + .65f * Mathf.PerlinNoise(s * .37f + 9f, i * 3.1f));      // kenara itilmiş kar, kum, çamur
            }
        }

        /// <summary>Yarış çizgisinin yandaki yeri (m): tekerlek izi buradan geçer.</summary>
        float YarisCizgisi(float s) => Mathf.Clamp(-At(s + 7f).Egri * 95f, -3.4f, 3.4f);

        /// <summary>Yol yüzeyinin mesh'i: paylaşılan köşe, düz ışık; uv = (yan m, yol boyu m, yarış çizgisi m, yarı genişlik m).</summary>
        sealed class YuzeyOrgu
        {
            readonly List<Vector3> _k = new List<Vector3>(), _n = new List<Vector3>(); readonly List<Vector4> _u = new List<Vector4>(); readonly List<int> _t = new List<int>(); int _s = 1;
            public void Kesit(Vector3[] p, Vector3[] n, Vector4[] u) { _k.AddRange(p); _n.AddRange(n); _u.AddRange(u); _s = p.Length; }
            /// <summary>Son iki kesiti birleştirir.</summary>
            public void Bagla() { int b = _k.Count - _s, a = b - _s; if (a < 0) return; for (int i = 0; i + 1 < _s; i++) { _t.Add(a + i); _t.Add(b + i); _t.Add(a + i + 1); _t.Add(a + i + 1); _t.Add(b + i); _t.Add(b + i + 1); } }
            public Mesh Bitir(string ad)
            {
                if (_t.Count == 0) { _k.Clear(); _n.Clear(); _u.Clear(); return null; }
                var m = new Mesh { name = ad, hideFlags = HideFlags.DontSave }; m.SetVertices(_k); m.SetNormals(_n); m.SetUVs(0, _u); m.SetTriangles(_t, 0); m.UploadMeshData(true); _k.Clear(); _n.Clear(); _u.Clear(); _t.Clear(); return m;
            }
        }

        static readonly float[] KolBoya = { -1f, -.5f, 0f, .5f, 1f }; readonly Vector3[][] _kk = new Vector3[2][]; Vector4[] _ku;
        void YuzeyKesiti(YuzeyOrgu y, float s)
        {
            float w = s < 0f || s > _toplam ? Yari : Yol.HalfWidthAt(s), c = YarisCizgisi(s); int n = Yuzey.Ham ? 7 : 5; if (_ku == null) { _kk[0] = new Vector3[n]; _kk[1] = new Vector3[n]; _ku = new Vector4[n]; }
            var ileri = Nokta(s + .6f, 0f) - Nokta(s - .6f, 0f);
            for (int i = 0; i < n; i++)
            {
                float l = Yuzey.Ham ? i == 0 ? -w - .55f : i == 6 ? w + .55f : KolBoya[i - 1] * w : KolBoya[i] * w; _kk[0][i] = Nokta(s, l); if (Yuzey.Ham && (i == 0 || i == 6)) _kk[0][i].y += .04f;
                _ku[i] = new Vector4(l, s + _on, c, w);
            }
            var up = Vector3.Cross(ileri, _kk[0][n - 1] - _kk[0][0]).normalized; if (up.y < 0f) up = -up; for (int i = 0; i < n; i++) _kk[1][i] = up;
            y.Kesit(_kk[0], _kk[1], _ku);
        }

        /// <summary>Boyasız yolun kenar kazıkları: düzde 12 m, virajda 6 m arayla; virajı ve hızı uzaktan okutur.</summary>
        void Kaziklar(Ekle ekle)
        {
            var o = new DunyaOrgu(); Color a = Yuzey.Kazik.linear, b = Yuzey.KazikTepe.linear; float bas = S0; var c = new Vector3[8];
            void Kutu(Vector3 p, Vector3 x, Vector3 z, float y0, float y1, float r0, float r1, Color k)
            {
                for (int i = 0; i < 8; i++) { float r = i < 4 ? r0 : r1; c[i] = p + x * ((i & 1) == 0 ? -r : r) + z * ((i & 2) == 0 ? -r : r); c[i].y = p.y + (i < 4 ? y0 : y1); }
                o.Dort(c[4], c[5], c[6], c[7], k); o.Dort(c[0], c[1], c[4], c[5], Carp(k, .92f), 0, false); o.Dort(c[3], c[2], c[7], c[6], Carp(k, .92f), 0, false); o.Dort(c[2], c[0], c[6], c[4], k, 0, false); o.Dort(c[1], c[3], c[5], c[7], k, 0, false);
            }
            for (int m = 0; m < (int)(S1 - S0) - 4; m += 6)
            {
                float s = S0 + m; var q = At(s); bool viraj = Mathf.Abs(q.Egri) > .012f; if (!viraj && m % 12 != 0 || Bosluk(s) || q.Tur == (int)ShapeKind.Ramp) continue;
                var x = Sag(s); x.y = 0f; var z = new Vector3(-x.z, 0f, x.x);
                foreach (float w in new[] { -1f, 1f })
                {
                    var p = Nokta(s, w * (Dis(q.Hw) - .28f)); float r = Mathf.PerlinNoise(m * .7f, w * 5f + 7f) - .5f; p += z * r * .3f; var ust = p + x * r * .10f;
                    Kutu(p, x, z, -.1f, .72f, .055f, .050f, a); Kutu(ust, x, z, .72f, .98f, .062f, .058f, viraj && m % 12 != 0 ? B.Bordur : b);
                }
                if (s - bas > Dilim) { ekle(o.Bitir("Kazik"), 0); bas = s; }
            }
            ekle(o.Bitir("Kazik"), 0);
        }

        /// <summary>Rıhtım boyunca betona gömülü vinç rayları.</summary>
        void Raylar(Ekle ekle)
        {
            var o = new DunyaOrgu(); Color cel = new Color(.42f, .45f, .49f), yuva = new Color(.035f, .037f, .042f); float bas = S0;
            for (float s = S0; s < S1 - 3f; s += 1.5f)
            {
                if (!Bosluk(s) && !Bosluk(s + 1.5f)) foreach (float l in new[] { -6.1f, -4.7f, 4.7f, 6.1f })
                {
                    if (Mathf.Abs(l) > At(s).Hw - .3f || Mathf.Abs(l) > At(s + 1.5f).Hw - .3f) continue;
                    Vector3 P(float u, float k, float dy) { var p = Nokta(u, l + k); p.y += dy; return p; }
                    o.Dort(P(s, -.13f, .018f), P(s, .13f, .018f), P(s + 1.5f, -.13f, .018f), P(s + 1.5f, .13f, .018f), yuva); o.Dort(P(s, -.045f, .026f), P(s, .045f, .026f), P(s + 1.5f, -.045f, .026f), P(s + 1.5f, .045f, .026f), cel, 1);
                }
                if (s - bas > Dilim) { ekle(o.Bitir("Ray"), 4); bas = s; }
            }
            ekle(o.Bitir("Ray"), 4);
        }

        void Cizgiler(Ekle ekle)
        {
            var o = new DunyaOrgu(); Color c = Carp(B.Kenar, .92f);
            Vector3 P(float s, float l, float dy) { var p = Nokta(s, l); p.y += dy; return p; }
            float bas = S0;
            for (float s = S0; s < S1 - 6f; s += 1f)
            {
                int m = Mathf.RoundToInt(s + _on);
                var q = At(s);
                if (!Yuzey.Ham && m % 9 < 3 && q.Tur != (int)ShapeKind.Narrow && !Bosluk(s) && !Bosluk(s + 1f))
                    foreach (float f in new[] { -.4f, .4f }) { float l = q.Hw * f; o.Dort(P(s, l - .09f, .035f), P(s, l + .09f, .035f), P(s + 1f, l - .09f, .035f), P(s + 1f, l + .09f, .035f), c); }
                bool rampa = q.Tur == (int)ShapeKind.Ramp && q.U < 20f && Mathf.FloorToInt(q.U) % 4 == 2, tumsek = q.Tur == (int)ShapeKind.Bump && Mathf.FloorToInt(q.U) == 3;
                if (rampa || tumsek)
                    foreach (float w in new[] { -1f, 1f }) { var k = Lin(rampa ? 0xc98f1c : 0xbdb9ae); o.Dort(P(s + 1.6f, 0f, .05f), P(s + .7f, 0f, .05f), P(s + .9f, w * 2.6f, .05f), P(s, w * 2.6f, .05f), k); }
                if (s - bas > Dilim) { ekle(o.Bitir("Cizgi"), 1); bas = s; }
            }
            // start ve bitiş: damalı çizgi
            foreach (float s0 in new[] { StartCizgisi, _toplam - 1.6f })
                for (int i = 0; i < 3; i++) for (int j = 0; j < 12; j++)
                { float w = Yari / 6f, l = -Yari + j * w; o.Dort(P(s0 + i * .8f, l, .045f), P(s0 + i * .8f, l + w, .045f), P(s0 + i * .8f + .8f, l, .045f), P(s0 + i * .8f + .8f, l + w, .045f), Lin((i + j) % 2 != 0 ? 0xf4f4f4 : 0x17181c)); }
            ekle(o.Bitir("Cizgi"), 1);
        }

        /// <summary>
        /// Yolun yüzeyi: enine ekler, kenar kesikleri ve viraj öncesi sıklaşan fren çizgileri (gerçek pistteki gibi).
        /// Hız bunların akışından okunur. Yazı ya da süs yoktur.
        /// </summary>
        void YolDokusu(Ekle ekle)
        {
            var o = new DunyaOrgu(); var iz = new DunyaOrgu(); bool ham = Yuzey.Ham; Color ek = Carp(B.Yol, .66f), cizgi = Carp(B.Kenar, .92f), fren = ham ? Carp(Yuzey.Iz.linear, .80f) : Color.Lerp(B.Yol, B.Kenar, .62f); float bas = S0;
            Vector3 P(float s, float l, float dy) { var p = Nokta(s, l); p.y += dy; return p; }
            bool Duz(float s) { int t = At(s).Tur; return t != (int)ShapeKind.Ramp && t != (int)ShapeKind.Bump && !Bosluk(s); }
            for (float s = S0 + 6f; !ham && s < S1 - 8f; s += 1f)      // boyasız yolda ek ve şerit yok
            {
                int m = Mathf.RoundToInt(s + _on); float hw = At(s).Hw;
                if (m % 24 == 0 && Duz(s)) for (float l = -hw; l < hw - .01f; l += hw * .25f) iz.Dort(P(s, l, .015f), P(s, l + hw * .25f, .015f), P(s + .13f, l, .015f), P(s + .13f, l + hw * .25f, .015f), ek);
                if (m % 4 < 2 && Duz(s)) foreach (float w in new[] { -1f, 1f }) o.Dort(P(s, w * (hw - .42f), .03f), P(s, w * (hw - .24f), .03f), P(s + 1f, w * (hw - .42f), .03f), P(s + 1f, w * (hw - .24f), .03f), cizgi);
                if (s - bas > Dilim) { ekle(o.Bitir("Cizgi"), 1); ekle(iz.Bitir("Yama"), 4); bas = s; }
            }
            // fren çizgileri: viraja yaklaştıkça sıklaşır; ne kadar geriden başlayacağı virajın yarıçapından gelir
            for (int i = 1; i < _d.Count; i++)
            {
                if (Mathf.Abs(_d[i].Egri) <= .012f || Mathf.Abs(_d[i - 1].Egri) > .012f) continue;
                float g = 0f; for (int j = i; j < _d.Count && Mathf.Abs(_d[j].Egri) > .012f; j++) g = Mathf.Max(g, Mathf.Abs(_d[j].Egri));
                float son = i - _on, vv = 11f / g, uzun = Mathf.Clamp((36f * 36f - vv) / 20f, 0f, 62f); if (uzun < 12f) continue;
                for (float d = 5f, ara = 3.2f; d < uzun; d += ara, ara *= 1.22f)
                {
                    float s = son - d; if (s < 4f || !Duz(s) || Mathf.Abs(At(s).Egri) > .012f) continue; float hw = At(s).Hw, k = hw * .40f;
                    foreach (float w in new[] { -1f, 1f }) o.Dort(P(s, w * k, .028f), P(s, w * (hw - .75f), .028f), P(s + .42f, w * k, .028f), P(s + .42f, w * (hw - .75f), .028f), fren);
                }
            }
            ekle(o.Bitir("Cizgi"), 1); ekle(iz.Bitir("Yama"), 4);
        }

        /// <summary>Gridin en öndeki aracının burnunun önü.</summary>
        public const float StartCizgisi = 41f;

        void Kaldirim(Ekle ekle)
        {
            const float d = 1.5f, l0 = Omuz, l1 = Omuz + 5.5f; var o = new DunyaOrgu(); Color k0 = Lin(0xa8a49b), k1 = Lin(0x8f8c85), e = Lin(0xe4e1d8); float bas = S0;
            for (float s = S0; s < S1 - d - 1f; s += d)
            {
                float a = Dis(At(s).Hw) - Omuz, b = Dis(At(s + d).Hw) - Omuz;
                foreach (float w in new[] { -1f, 1f })
                {
                    for (float l = l0; l < l1; l += d)
                    {
                        float q = R(); var k = Carp(Color.Lerp(k0, k1, q * q), R(.97f, 1.03f));
                        o.Dort(Nokta(s, w * (a + l), .05f), Nokta(s, w * (a + l + d), .05f), Nokta(s + d, w * (b + l), .05f), Nokta(s + d, w * (b + l + d), .05f), k);
                    }
                    Vector3 A = Nokta(s, w * (a + l0), -.02f), A2 = Nokta(s + d, w * (b + l0), -.02f), U = A, U2 = A2; U.y = U2.y = .17f;
                    o.Dort(A, A2, U, U2, e, 0, false);
                    o.Dort(U, Nokta(s, w * (a + l0 + .28f), .17f), U2, Nokta(s + d, w * (b + l0 + .28f), .17f), e);
                }
                if (s - bas > Dilim) { ekle(o.Bitir("Kaldirim"), 0); bas = s; }
            }
            ekle(o.Bitir("Kaldirim"), 0);
        }

        // yol boyunca biçilmiş çim ya da toprak bant
        void Bant(Ekle ekle)
        {
            const float d = 2f; var o = new DunyaOrgu(); float bas = S0; var e = new Vector3[4];
            for (float s = S0; s < S1 - d - 1f; s += d)
            {
                float u = Dis(At(s).Hw) - Omuz, v = Dis(At(s + d).Hw) - Omuz; var k = (B.BicimDuz ? 1 : Mathf.FloorToInt((s + _on) / 8f) % 2) != 0 ? B.Bicim1 : B.Bicim2;
                foreach (float w in new[] { -1f, 1f })
                    for (float l = Omuz; l < B.BicimGenislik + Omuz - 1.5f; l += 2.1f)
                    {
                        if (B.Deniz && w > 0f && !B.Rihtim && l > 4f) continue;
                        for (int i = 0; i < 4; i++) { float q = l + (i % 2) * 2.1f; e[i] = Nokta(i < 2 ? s : s + d, w * ((i < 2 ? u : v) + q), .05f - .035f * Ss(0f, B.BicimGenislik, q)); }
                        bool ust = false; for (int i = 0; i < 4 && !ust; i++) { var n = EnYakin(e[i].x, e[i].z); ust = n.D < Dis(n.Hw) - .6f; }
                        if (!ust) o.Dort(e[0], e[1], e[2], e[3], Carp(k, R(.93f, 1.05f)));
                    }
                if (s - bas > Dilim) { ekle(o.Bitir("Bant"), 0); bas = s; }
            }
            ekle(o.Bitir("Bant"), 0);
        }

        void Arazi(Ekle ekle)
        {
            Sinir(out float x0, out float x1, out float z0, out float z1); const float D = 5.5f; const int Kare = 18;
            int nx = Mathf.CeilToInt((x1 - x0) / D), nz = Mathf.CeilToInt((z1 - z0) / D);
            var g = new Vector3[(nx + 1) * (nz + 1)]; var n = new float[g.Length];
            for (int i = 0; i <= nx; i++) for (int j = 0; j <= nz; j++)
            {
                float x = x0 + (i + .32f * Mathf.Sin(j * 2.7f + i)) * D, z = z0 + (j + .32f * Mathf.Sin(i * 1.9f + j * 3f)) * D; var q = EnYakin(x, z);
                g[i * (nz + 1) + j] = new Vector3(x, ZeminY(x, z, q), z); n[i * (nz + 1) + j] = q.D - q.Hw;
            }
            Color[] kum = { Lin(0xe6d3ac), Lin(0xe2cea6), Lin(0xe9d8b4) }, ot = { Lin(0x5d7a34), Lin(0x6b8739), Lin(0x4f6b2f) }; Color k0 = Lin(0x9c8a66), k1 = Lin(0xc2a678);
            var o = new DunyaOrgu(); var t = new int[6];
            for (int I = 0; I < nx; I += Kare) for (int J = 0; J < nz; J += Kare)
            {
                for (int i = I; i < Mathf.Min(nx, I + Kare); i++) for (int j = J; j < Mathf.Min(nz, J + Kare); j++)
                {
                    int a = i * (nz + 1) + j, b = a + 1, c = a + nz + 1, d = c + 1;
                    float en = Mathf.Min(Mathf.Min(n[a], n[b]), Mathf.Min(n[c], n[d])), cok = Mathf.Max(Mathf.Max(n[a], n[b]), Mathf.Max(n[c], n[d]));
                    if (en < .2f && cok < 1.2f || en > 86f) continue;   // yolun altı ve görünmeyen dip
                    t[0] = a; t[1] = b; t[2] = c; t[3] = c; t[4] = b; t[5] = d;
                    for (int q = 0; q < 6; q += 3)
                    {
                        Vector3 v0 = g[t[q]], v1 = g[t[q + 1]], v2 = g[t[q + 2]]; float y = (v0.y + v1.y + v2.y) / 3f;
                        var k = Carp(Color.Lerp(B.Zemin1, B.Zemin2, Mathf.Clamp01(.5f + 1.1f * Nz(v0.x, v0.z, 1.7f))), .9f + .18f * R());
                        if (B.Deniz && !B.Rihtim)
                        {
                            var e = EnYakin((v0.x + v1.x) / 2f, (v0.z + v1.z) / 2f); float u = y - B.SuY;
                            k = e.L > 0f ? Color.Lerp(Color.Lerp(k0, k1, Ss(-.4f, .35f, u)), kum[_r.Next(3)], Ss(.3f, 1.1f, u)) : ot[_r.Next(3)];
                        }
                        else if (y < B.SuY + 1.1f) k = Color.Lerp(k, B.Zemin2, .5f);
                        o.Uc(v0, v1, v2, k);
                    }
                }
                ekle(o.Bitir("Arazi"), 0);
            }
        }

        public void Sinir(out float x0, out float x1, out float z0, out float z1)
        {
            x0 = z0 = 1e9f; x1 = z1 = -1e9f;
            foreach (var q in _d) { x0 = Mathf.Min(x0, q.X); x1 = Mathf.Max(x1, q.X); z0 = Mathf.Min(z0, q.Z); z1 = Mathf.Max(z1, q.Z); }
            const float M = 96f; x0 -= M; x1 += M; z0 -= M; z1 += M;
        }

        // ufka uzanan ova: iki tonlu, uzaklaştıkça seyrelen ağ
        void Ova(Ekle ekle)
        {
            Sinir(out float x0, out float x1, out float z0, out float z1); float ox = (x0 + x1) / 2f, oz = (z0 + z1) / 2f; const int N = 150; float c = Mathf.Max(6f, Mathf.Max(x1 - x0, z1 - z0) / N * 1.15f);
            float Q(int i) { float u = i / (float)N * 2f - 1f, a = Mathf.Abs(u) * N / 2f * c, f = N / 2f * c * .56f; float t = Mathf.Max(0f, a - f); return Mathf.Sign(u) * (a + t * t * .055f); }
            var g = new Vector3[(N + 1) * (N + 1)];
            for (int j = 0; j <= N; j++) for (int i = 0; i <= N; i++)
            {
                float x = ox + Q(i) + (R() - .5f) * c * .7f, z = oz + Q(j) + (R() - .5f) * c * .7f, u = 1e9f;
                for (int k = 0; k < _d.Count; k += 7) { float dx = _d[k].X - x, dz = _d[k].Z - z; u = Mathf.Min(u, dx * dx + dz * dz); }
                g[j * (N + 1) + i] = new Vector3(x, B.Ova + B.OvaDalga * Ss(56f, 104f, Mathf.Sqrt(u)) * Mathf.Max(0f, Nz(x, z, .35f)), z);
            }
            var o = new DunyaOrgu(); const int K = 25;
            for (int J = 0; J < N; J += K) for (int I = 0; I < N; I += K)
            {
                for (int j = J; j < J + K; j++) for (int i = I; i < I + K; i++)
                {
                    int a = j * (N + 1) + i, b = a + 1, d = a + N + 1, e = d + 1; bool k = R() < .5f;
                    Yuz(o, g[a], g[d], k ? g[b] : g[e]); if (k) Yuz(o, g[b], g[d], g[e]); else Yuz(o, g[a], g[e], g[b]);
                }
                ekle(o.Bitir("Ova"), 0);
            }
        }

        void Yuz(DunyaOrgu o, Vector3 a, Vector3 b, Vector3 c)
        {
            float m = Mathf.Clamp01(.5f + .9f * Nz(a.x, a.z, .32f) + .35f * Nz(a.x, a.z, 1.3f));
            o.Uc(a, b, c, Carp(Color.Lerp(B.Zemin1, B.Zemin2, m), .90f + .18f * R()));
        }

        void Neon(Ekle ekle)
        {
            foreach (float w in new[] { -1f, 1f })
            {
                var o = new DunyaOrgu(); var k = Lin(w < 0f ? 0x2bf5ff : 0xff2e97); float bas = S0;
                for (float s = S0; s < S1 - 2f; s += 2f)
                {
                    if (!Bosluk(s) && !Bosluk(s + 2f))
                    {
                        Vector3 A = Nokta(s, w * (Dis(At(s).Hw) - .2f)), C = Nokta(s + 2f, w * (Dis(At(s + 2f).Hw) - .2f)), U = A, V = C; A.y += .55f; U.y += .75f; C.y += .55f; V.y += .75f;
                        o.Dort(A, U, C, V, k, 0, false);
                    }
                    if (s - bas > Dilim) { ekle(o.Bitir("Neon"), 2); bas = s; }
                }
                ekle(o.Bitir("Neon"), 2);
            }
        }

        // projektör ve sokak lambalarının yola düşen ışığı
        void IsikHavuzu(Ekle ekle)
        {
            var o = new DunyaOrgu(); var c = Lin(0xffe4b4); float r = B.Gece ? 1f : .55f; const int n = 9; var K = new float[(n + 1) * (n + 1)]; var P = new Vector3[K.Length]; int say = 0;
            foreach (var i in B.Isiklar)
            {
                float R0 = i.Yaricap, hw = At(i.Mesafe).Hw;
                for (int a = 0; a <= n; a++) for (int b = 0; b <= n; b++)
                {
                    float s = Mathf.Clamp(i.Mesafe + (a / (float)n * 2f - 1f) * R0, S0, S1 - 2f), l = Mathf.Clamp(i.Yan + (b / (float)n * 2f - 1f) * R0, -hw - 6f, hw + 6f);
                    float dx = (s - i.Mesafe) / R0, dy = (l - i.Yan) / R0; var p = Nokta(s, l); p.y += .045f; P[a * (n + 1) + b] = p;
                    K[a * (n + 1) + b] = Mathf.Pow(Mathf.Max(0f, 1f - Mathf.Sqrt(dx * dx + dy * dy)), 1.7f) * .18f * r;
                }
                for (int a = 0; a < n; a++) for (int b = 0; b < n; b++)
                {
                    int q = a * (n + 1) + b; float k = (K[q] + K[q + 1] + K[q + n + 1] + K[q + n + 2]) / 4f; if (k < .002f) continue;
                    o.Dort(P[q], P[q + 1], P[q + n + 1], P[q + n + 2], Carp(c, k));
                }
                if (++say % 6 == 0) ekle(o.Bitir("IsikHavuzu"), 3);
            }
            ekle(o.Bitir("IsikHavuzu"), 3);
        }

        /// <summary>Kıyıya uzaklık dokusu (karada +, suda −; su gölgelendiricisi derinlik rengi ve köpük için okur).</summary>
        public Texture2D KiyiDokusu(out Vector4 yer)
        {
            Sinir(out float x0, out float x1, out float z0, out float z1); const int n = 320; float ox = (x0 + x1) / 2f, oz = (z0 + z1) / 2f, ex = Mathf.Max(x1 - x0, z1 - z0) + 60f;
            var v = new ushort[n * n];
            for (int j = 0; j < n; j++) for (int i = 0; i < n; i++)
            {
                float x = ox + ex * ((i + .5f) / n - .5f), z = oz + ex * ((j + .5f) / n - .5f); var q = EnYakin(x, z);
                float d = Mathf.Clamp((ZeminY(x, z, q) - B.SuY) * 3.2f, -60f, 40f) - (q.L > 0f && q.D < 98.5f ? Mathf.Max(0f, q.D - Dis(q.Hw) - 3.5f - B.SuGenislik) * .55f : 0f);
                v[j * n + i] = Mathf.FloatToHalf(d);
            }
            var t = new Texture2D(n, n, TextureFormat.RHalf, false, true) { name = "Kiyi", wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.DontSave };
            t.SetPixelData(v, 0); t.Apply(false, true);
            yer = new Vector4(ox, oz, ex, B.SuY);
            return t;
        }

        /// <summary>Uzak kütlenin eteği yola uzanıyorsa yol çevresinde oyulur: 15 m'ye kadar yolun altında, 42 m'de kendi yüksekliğinde.</summary>
        public bool YoluAc(Vector3[] dunya)
        {
            bool degisti = false; Vector3 lo = dunya[0], hi = lo; foreach (var p in dunya) { lo = Vector3.Min(lo, p); hi = Vector3.Max(hi, p); }
            var Y = new List<Dugum>(); for (int i = 0; i < _d.Count; i += 4) { var q = _d[i]; if (q.X > lo.x - 45f && q.X < hi.x + 45f && q.Z > lo.z - 45f && q.Z < hi.z + 45f) Y.Add(q); }
            if (Y.Count == 0) return false;
            for (int i = 0; i < dunya.Length; i++)
            {
                float u = 1e9f; foreach (var q in Y) { float dx = q.X - dunya[i].x, dz = q.Z - dunya[i].z; u = Mathf.Min(u, dx * dx + dz * dz); }
                if (u >= 1764f) continue;
                float t = Ss(15f, 42f, Mathf.Sqrt(u)); if (dunya[i].y <= -1.1f && t >= 1f) continue;
                dunya[i].y = Mathf.Min(dunya[i].y, Mathf.Lerp(-1.1f, dunya[i].y, t)); degisti = true;
            }
            return degisti;
        }
    }
}
