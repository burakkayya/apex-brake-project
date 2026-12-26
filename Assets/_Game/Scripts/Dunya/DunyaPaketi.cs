using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;

namespace ApexBrake.Dunya
{
    /// <summary>Model parçası: tek mesh; hareketliyse kendi menteşesi ve hareketi vardır.</summary>
    public sealed class DunyaParca
    {
        public string Ad;
        public Mesh Mesh;
        public int Hareket;            // 0 yok, 1 döner, 2 sallanır, 3 menteşe, 4 kayar, 5 nabız, 6 akar
        public bool Surekli;           // her zaman oynar (yoksa yalnız çarpışmada)
        public Vector3 Pivot, Eksen;
        public float Miktar, Hiz;
        /// <summary>Lamba parçasında tek tek lambalar (parçanın kendi uzayında); ışık halesi bunların üstüne oturur.</summary>
        public List<Bounds> Lambalar;
    }

    public sealed class DunyaModel
    {
        public string Ad;
        public Vector3 Boyut;
        public DunyaParca[] Parcalar;
    }

    public sealed class DunyaArabaBilgi
    {
        public string Anahtar, Ad;
        public float TekerYaricapi;
        public bool SariFar;
        public Color Boya, Boya2, Boya3;
        /// <summary>Grafik: kare no (atlasta), var mı, ışıma, sedef.</summary>
        public Vector4 Desen;
        /// <summary>Hava freni: y, z, açı (rad), kalkış. Kapaklar: x, y, z, açı. Koltuk: y, z.</summary>
        public Vector4 Kanat, Kapak; public Vector2 Koltuk;
        /// <summary>Egzoz uçları: yer (xyz), yarıçap (w).</summary>
        public Vector4[] Egzoz;
    }

    public struct DunyaNesne
    {
        public int Model;
        public Vector3 Konum, Olcek;
        public Quaternion Donus;
        public int Tur;                // 0 sabit, 1 balon, 2 kuş, 3 uçan, 4 eteği yolda oyulan dağ
        public float Faz;
        public float E0, E1, E2, E3, E4, E5;
    }

    public struct DunyaKutu { public Vector3 Konum, Boyut; public float Yaw; public Color Renk; }
    public struct DunyaIsik { public float Mesafe, Yan, Yaricap; }

    /// <summary>Mağara kubbesi gibi hazır üçgenler (renk doğrusal ışıma).</summary>
    public sealed class DunyaHam { public bool Huzme; public Vector3[] Kose; public Color[] Renk; }

    /// <summary>Bir bölümün göğü, ışığı, zemini ve yerleşimi (stüdyoda onaylanan sahne; unitypaket.py yazar).</summary>
    public sealed class DunyaBolum
    {
        public string Ad, Dunya;      // Dunya: hangi pakete ait (yol yüzeyi buna göre)
        public float On, Son, Uzunluk;
        public Vector3 Gunes;
        public Color Zemin1, Zemin2, Yol, Kenar, Bordur, Toz;
        public float SisYogunlugu, TepeYuksekligi, Duz, Ova, OvaDalga, SuY, SuGenislik, Isima;
        public bool Deniz, Rihtim, Islak, NeonSerit;
        public string Hava;
        public float GunesSiddeti; public Vector3 GunesRengi;
        public float GokSiddeti, Pozlama, GunesYuksekligi, Far, CamIsik;
        public bool Lambali, Gece;
        public float Kuzey, Tipi;
        public Vector3 Tepe, Orta, Ufuk, Hale, Sis, BulutIsik, BulutGolge;
        public Vector4 Bulutsu;
        public string Doga;
        public Vector3 IsikTepe, IsikUfuk, IsikGunes;
        public bool Kaldirim, Bicim, BicimDuz;
        public Color Bicim1, Bicim2;
        public float BicimGenislik;
        public DunyaNesne[] Nesneler;
        public DunyaKutu[] Kutular;
        public DunyaNesne[] Bulutlar;
        public DunyaIsik[] Isiklar;
        public DunyaHam[] Hamlar;
    }

    /// <summary>
    /// Dünya paketi (Resources/Dunya/&lt;dünya&gt;.bytes): kullanılan modeller, beş araba ve on bölüm. Modeller istendikçe açılır;
    /// yarışta yalnız o bölümde geçen modeller bellekte durur.
    /// </summary>
    public sealed class DunyaPaketi : IDisposable
    {
        /// <summary>Dünya sırası LevelCatalog ile aynıdır (1 tabanlı).</summary>
        public static readonly string[] Anahtarlar =
        {
            "sehir", "pist", "kar", "col", "orman", "sahil", "liman", "dag", "volkan", "otoyol",
            "kanyon", "sanayi", "metropol", "maden", "yeralti", "neon", "uzay",
        };

        readonly byte[] _veri;
        readonly string[] _modelAdlari;
        readonly int[] _yer, _boy;
        readonly DunyaModel[] _modeller;
        readonly DunyaModel[] _arabaModelleri;
        readonly DunyaArabaBilgi[] _arabalar;
        readonly int _bolumSayisi;

        public string Anahtar { get; }
        public string Ad { get; }
        public IReadOnlyList<DunyaArabaBilgi> Arabalar => _arabalar;
        public int BolumSayisi => _bolumSayisi;
        public int ModelSayisi => _modelAdlari.Length;
        public string ModelAdi(int i) => _modelAdlari[i];

        public static DunyaPaketi Yukle(int dunya)
        {
            if (dunya < 1 || dunya > Anahtarlar.Length) throw new ArgumentOutOfRangeException(nameof(dunya));
            var ad = Anahtarlar[dunya - 1];
            var ta = Resources.Load<TextAsset>("Dunya/" + ad);
            if (ta == null) return null;
            var p = new DunyaPaketi(ad, ta.bytes);
            Resources.UnloadAsset(ta);
            return p;
        }

        public DunyaPaketi(string anahtar, byte[] veri)
        {
            Anahtar = anahtar;
            _veri = veri;
            var r = new Okur(veri);
            if (r.I32() != 0x32594E44) throw new InvalidDataException("Dunya paketi degil: " + anahtar);   // "DNY2"
            Ad = r.Yazi();
            _modelAdlari = new string[r.I32()];
            for (int i = 0; i < _modelAdlari.Length; i++) _modelAdlari[i] = r.Yazi();
            _arabalar = new DunyaArabaBilgi[r.I32()];
            for (int i = 0; i < _arabalar.Length; i++)
            {
                var a = _arabalar[i] = new DunyaArabaBilgi { Anahtar = r.Yazi(), Ad = r.Yazi(), TekerYaricapi = r.F(), SariFar = r.U8() == 1, Boya = new Color(r.F(), r.F(), r.F()), Boya2 = new Color(r.F(), r.F(), r.F()), Boya3 = new Color(r.F(), r.F(), r.F()) };
                a.Desen = r.V4(); a.Kanat = r.V4(); a.Kapak = r.V4(); a.Koltuk = new Vector2(r.F(), r.F()); a.Egzoz = new Vector4[r.U8()]; for (int k = 0; k < a.Egzoz.Length; k++) a.Egzoz[k] = r.V4();
            }
            _bolumSayisi = r.I32();
            int n = r.I32();
            _yer = new int[n]; _boy = new int[n];
            for (int i = 0; i < n; i++) { _yer[i] = r.I32(); _boy[i] = r.I32(); }
            _modeller = new DunyaModel[_modelAdlari.Length];
            _arabaModelleri = new DunyaModel[_arabalar.Length];
        }

        Okur Blok(int i)
        {
            using (var z = new DeflateStream(new MemoryStream(_veri, _yer[i], _boy[i]), CompressionMode.Decompress))
            using (var m = new MemoryStream(_boy[i] * 4)) { z.CopyTo(m); return new Okur(m.ToArray()); }
        }

        /// <summary>Model; <paramref name="okunur"/> ise mesh verisi bellekte de tutulur (kopyası değiştirilecek dağlar için).</summary>
        public DunyaModel Model(int i, bool okunur = false)
        {
            var m = _modeller[i];
            if (m != null && (!okunur || m.Parcalar[0].Mesh.isReadable)) return m;
            if (m != null) foreach (var p in m.Parcalar) Yok(p.Mesh);
            return _modeller[i] = ModelOku(Blok(i), _modelAdlari[i], okunur);
        }
        public DunyaModel Araba(int i) => _arabaModelleri[i] ?? (_arabaModelleri[i] = ModelOku(Blok(_modelAdlari.Length + i), _arabalar[i].Anahtar));
        public DunyaBolum Bolum(int bolum) { var b = BolumOku(Blok(_modelAdlari.Length + _arabalar.Length + bolum - 1)); b.Dunya = Anahtar; return b; }

        public void Dispose()
        {
            foreach (var l in new[] { _modeller, _arabaModelleri })
                for (int i = 0; i < l.Length; i++)
                {
                    if (l[i] != null) foreach (var p in l[i].Parcalar) Yok(p.Mesh);
                    l[i] = null;
                }
        }

        public static void Yok(UnityEngine.Object o)
        {
            if (o == null) return;
            if (Application.isPlaying) UnityEngine.Object.Destroy(o); else UnityEngine.Object.DestroyImmediate(o);
        }

        // ---- okuma ----------------------------------------------------------------

        static DunyaModel ModelOku(Okur r, string ad, bool okunur = false)
        {
            var m = new DunyaModel { Ad = ad, Boyut = r.V3() };
            m.Parcalar = new DunyaParca[r.U8()];
            for (int i = 0; i < m.Parcalar.Length; i++)
            {
                var p = m.Parcalar[i] = new DunyaParca { Ad = r.Yazi(), Hareket = r.U8(), Pivot = r.V3() };
                if (p.Hareket != 0) { p.Surekli = r.U8() == 1; p.Eksen = r.V3(); p.Miktar = r.F(); p.Hiz = r.F(); }
                if (p.Ad.StartsWith("lamp_")) p.Lambalar = new List<Bounds>();
                p.Mesh = MeshOku(r, ad + "." + p.Ad, okunur, p.Lambalar);
            }
            return m;
        }

        // birbirine 9 cm'den yakın üçgenler tek lambadır; iki yana uzanan şerit iki uç sayılır; küçükler elenir
        static void LambaAyir(DunyaKose[] v, int[] ix, List<Bounds> l)
        {
            for (int i = 0; i + 2 < ix.Length; i += 3)
            {
                var b = new Bounds(v[ix[i]].Konum, Vector3.zero); b.Encapsulate(v[ix[i + 1]].Konum); b.Encapsulate(v[ix[i + 2]].Konum);
                for (int k = l.Count - 1; k >= 0; k--) { var g = l[k]; g.Expand(.09f); if (!g.Intersects(b)) continue; b.Encapsulate(l[k]); l.RemoveAt(k); }
                l.Add(b);
            }
            for (int k = l.Count - 1; k >= 0; k--)
            {
                var b = l[k]; if (b.size.x * b.size.y < .0012f && l.Count > 2) { l.RemoveAt(k); continue; }
                if (b.size.x < .7f || b.min.x > -.2f || b.max.x < .2f) continue;
                float g = Mathf.Min(b.size.x * .5f, .5f); l.RemoveAt(k);
                foreach (float y in new[] { -1f, 1f }) l.Add(new Bounds(b.center + Vector3.right * (y * (b.extents.x - g * .5f)), new Vector3(g, b.size.y, b.size.z)));
            }
        }

        static Mesh MeshOku(Okur r, string ad, bool okunur, List<Bounds> lamba = null)
        {
            int nv = r.I32(), ni = r.I32();
            Vector3 lo = r.V3(), ex = r.V3();
            var v = new DunyaKose[nv];
            byte[] b = r.Veri;
            for (int k = 0; k < 3; k++)
            {
                int a = r.Yer; ushort q = 0; float o = k == 0 ? lo.x : k == 1 ? lo.y : lo.z, s = (k == 0 ? ex.x : k == 1 ? ex.y : ex.z) / 65535f;
                for (int i = 0; i < nv; i++)
                {
                    q += (ushort)(b[a + i] | b[a + nv + i] << 8);
                    float f = o + q * s;
                    if (k == 0) v[i].Konum.x = f; else if (k == 1) v[i].Konum.y = f; else v[i].Konum.z = f;
                }
                r.Yer += nv * 2;
            }
            int n = r.Yer, c = n + nv * 3, t = c + nv * 3, g = t + nv;
            for (int i = 0; i < nv; i++)
            {
                v[i].Nx = (sbyte)b[n + i]; v[i].Ny = (sbyte)b[n + nv + i]; v[i].Nz = (sbyte)b[n + 2 * nv + i]; v[i].Golge = (sbyte)(b[g + i] >> 1);
                v[i].Renk = new Color32(b[c + i], b[c + nv + i], b[c + 2 * nv + i], b[t + i]);
            }
            r.Yer = g + nv;
            var ix = new int[ni]; int d = 0, z = r.Yer;
            for (int i = 0; i < ni; i++)
            {
                uint q = (uint)(b[z + i] | b[z + ni + i] << 8 | b[z + 2 * ni + i] << 16 | b[z + 3 * ni + i] << 24);
                d += (int)(q >> 1) ^ -(int)(q & 1);
                ix[i] = d;
            }
            r.Yer += ni * 4;
            if (lamba != null) LambaAyir(v, ix, lamba);
            return DunyaKose.Kur(ad, v, nv, ix, ni, okunur);
        }

        DunyaBolum BolumOku(Okur r)
        {
            var b = new DunyaBolum { Ad = r.Yazi(), On = r.F(), Son = r.F(), Uzunluk = r.F(), Gunes = r.V3().normalized };
            b.Zemin1 = r.Renk(); b.Zemin2 = r.Renk(); b.Yol = r.Renk(); b.Kenar = r.Renk(); b.Bordur = r.Renk(); b.Toz = r.Renk();
            b.SisYogunlugu = r.F(); b.TepeYuksekligi = r.F(); b.Duz = r.F(); b.Ova = r.F(); b.OvaDalga = r.F(); b.SuY = r.F(); b.SuGenislik = r.F(); b.Isima = r.F();
            b.Deniz = r.U8() == 1; b.Rihtim = r.U8() == 1; b.Islak = r.U8() == 1; b.NeonSerit = r.U8() == 1; b.Hava = r.Yazi();
            b.GunesSiddeti = r.F(); b.GunesRengi = r.V3(); b.GokSiddeti = r.F(); b.Pozlama = r.F(); b.GunesYuksekligi = r.F(); b.Far = r.F(); b.CamIsik = r.F();
            b.Lambali = r.F() > 0.5f; b.Gece = r.F() > 0.5f; b.Kuzey = r.F(); b.Tipi = r.F();
            b.Tepe = r.V3(); b.Orta = r.V3(); b.Ufuk = r.V3(); b.Hale = r.V3(); b.Sis = r.V3(); b.BulutIsik = r.V3(); b.BulutGolge = r.V3();
            b.Bulutsu = new Vector4(r.F(), r.F(), r.F(), r.F()); b.Doga = r.Yazi();
            b.IsikTepe = r.V3(); b.IsikUfuk = r.V3(); b.IsikGunes = r.V3();
            b.Kaldirim = r.U8() == 1; b.Bicim = r.U8() == 1;
            if (b.Bicim) { b.Bicim1 = r.Renk(); b.Bicim2 = r.Renk(); b.BicimGenislik = r.F(); b.BicimDuz = r.U8() == 1; }
            b.Nesneler = new DunyaNesne[r.I32()];
            for (int i = 0; i < b.Nesneler.Length; i++)
            {
                var o = r.Nesne(); o.Tur = r.U8(); o.Faz = r.F();
                if (o.Tur == 1) o.E0 = r.F();
                else if (o.Tur == 2) { o.E0 = r.F(); o.E1 = r.F(); o.E2 = r.F(); o.E3 = r.F(); o.E4 = r.F(); o.E5 = r.F(); }
                else if (o.Tur == 3) { o.E0 = r.F(); o.E1 = r.F(); }
                b.Nesneler[i] = o;
            }
            b.Kutular = new DunyaKutu[r.I32()];
            for (int i = 0; i < b.Kutular.Length; i++) b.Kutular[i] = new DunyaKutu { Konum = r.V3(), Yaw = r.F(), Boyut = r.V3(), Renk = r.Renk() };
            b.Bulutlar = new DunyaNesne[r.I32()];
            for (int i = 0; i < b.Bulutlar.Length; i++) b.Bulutlar[i] = r.Nesne();
            b.Isiklar = new DunyaIsik[r.I32()];
            for (int i = 0; i < b.Isiklar.Length; i++) b.Isiklar[i] = new DunyaIsik { Mesafe = r.F(), Yan = r.F(), Yaricap = r.F() };
            b.Hamlar = new DunyaHam[r.I32()];
            for (int k = 0; k < b.Hamlar.Length; k++)
            {
                var h = b.Hamlar[k] = new DunyaHam { Huzme = r.U8() == 1 };
                int n = r.I32() * 3;
                h.Kose = new Vector3[n]; h.Renk = new Color[n];
                for (int i = 0; i < n; i++) h.Kose[i] = new Vector3(r.I16(), r.I16(), r.I16());
                for (int i = 0; i < n; i += h.Huzme ? 1 : 3)
                {
                    var c = new Color(r.Yarim(), r.Yarim(), r.Yarim(), 1f);
                    h.Renk[i] = c;
                    if (!h.Huzme) h.Renk[i + 1] = h.Renk[i + 2] = c;
                }
            }
            return b;
        }

        sealed class Okur
        {
            public readonly byte[] Veri;
            public int Yer;
            public Okur(byte[] v) { Veri = v; }
            public byte U8() => Veri[Yer++];
            public int U16() { int v = Veri[Yer] | Veri[Yer + 1] << 8; Yer += 2; return v; }
            public short I16() => (short)U16();
            public int I32() { int v = BitConverter.ToInt32(Veri, Yer); Yer += 4; return v; }
            public float F() { float v = BitConverter.ToSingle(Veri, Yer); Yer += 4; return v; }
            public float Yarim() => Mathf.HalfToFloat((ushort)U16());
            public Vector3 V3() => new Vector3(F(), F(), F());
            public Vector4 V4() => new Vector4(F(), F(), F(), F());
            public Color Renk() => new Color(F(), F(), F(), 1f);
            public string Yazi() { int n = U16(); var s = Encoding.UTF8.GetString(Veri, Yer, n); Yer += n; return s; }
            public DunyaNesne Nesne()
            {
                var o = new DunyaNesne { Model = U16(), Konum = V3() };
                o.Donus = new Quaternion(F(), F(), F(), F()).normalized;
                o.Olcek = V3();
                return o;
            }
        }
    }

    /// <summary>Köşe biçimi (20 bayt): konum, yön + gölge payı, renk (sRGB) + ışık sınıfı.</summary>
    [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
    public struct DunyaKose
    {
        public Vector3 Konum;
        public sbyte Nx, Ny, Nz, Golge;
        public Color32 Renk;

        static readonly VertexAttributeDescriptor[] Duzen =
        {
            new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3),
            new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.SNorm8, 4),
            new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4),
        };

        public static Mesh Kur(string ad, DunyaKose[] v, int nv, int[] ix, int ni, bool okunur)
        {
            const MeshUpdateFlags F = MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontRecalculateBounds;
            var m = new Mesh { name = ad, hideFlags = HideFlags.DontSave };
            m.SetVertexBufferParams(nv, Duzen);
            m.SetVertexBufferData(v, 0, 0, nv, 0, F);
            if (nv <= 65535)
            {
                var s = new ushort[ni];
                for (int i = 0; i < ni; i++) s[i] = (ushort)ix[i];
                m.SetIndexBufferParams(ni, IndexFormat.UInt16);
                m.SetIndexBufferData(s, 0, 0, ni, F);
            }
            else { m.SetIndexBufferParams(ni, IndexFormat.UInt32); m.SetIndexBufferData(ix, 0, 0, ni, F); }
            Vector3 lo = nv > 0 ? v[0].Konum : Vector3.zero, hi = lo;
            for (int i = 1; i < nv; i++) { lo = Vector3.Min(lo, v[i].Konum); hi = Vector3.Max(hi, v[i].Konum); }
            var b = new Bounds((lo + hi) * 0.5f, hi - lo);
            m.subMeshCount = 1;
            m.SetSubMesh(0, new SubMeshDescriptor(0, ni) { bounds = b, vertexCount = nv }, F);
            m.bounds = b;
            m.UploadMeshData(!okunur && Application.isPlaying);
            return m;
        }
    }
}
