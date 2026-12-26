using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using ApexBrake.Track;

namespace ApexBrake.Dunya
{
    /// <summary>
    /// Bir bölümün görünen sahnesi: zemin, modeller, gök, bulut, su. Yalnız sunumdur; çarpıştırıcı üretmez, fiziği değiştirmez.
    /// Hareketli parçalar, kuşlar, balonlar ve gök kubbesi her karede burada oynatılır.
    /// </summary>
    public sealed class DunyaSahnesi : MonoBehaviour
    {
        /// <summary>Boyuna göre uzaklıkta gizlenen katmanlar (küçük nesne uzakta çizilmez).</summary>
        public const int KatmanUfak = 20, KatmanKucuk = 21, KatmanOrta = 22, KatmanBuyuk = 23;
        public static readonly float[] KatmanUzaklik = { 85f, 170f, 330f, 700f };

        public DunyaBolum Bolum { get; private set; }
        public DunyaZemin Zemin { get; private set; }
        public Camera Kamera;
        public int NesneSayisi { get; private set; }
        public int BolumNo { get; private set; }

        struct Oynak { public Transform T; public DunyaParca P; public float Faz; public Vector3 Yer; }
        struct Canli { public Transform T; public int Tur; public Vector3 Bas; public DunyaNesne N; }

        /// <summary>Yolun üstünden geçen yapıların yerleri (m, sıralı).</summary>
        public readonly List<float> UstYerler = new List<float>();

        readonly List<Oynak> _oynak = new List<Oynak>();
        readonly List<Canli> _canli = new List<Canli>();
        readonly List<Object> _uretilen = new List<Object>();
        DunyaHava _hava; DunyaIsigi _isik; Texture2D _kiyi; Transform _gok, _bulut;
        Material _mNesne, _mBitki, _mZemin, _mCizgi, _mNeon, _mTopla, _mIz, _mYol;

        public static DunyaSahnesi Kur(Transform ebeveyn, DunyaPaketi paket, int bolum, TrackPath yol, IReadOnlyList<string> parcalar)
        {
            var go = new GameObject("Dunya_" + paket.Anahtar + "_" + bolum);
            go.transform.SetParent(ebeveyn, false);
            go.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            var s = go.AddComponent<DunyaSahnesi>();
            s.KurIc(paket, bolum, yol, parcalar);
            return s;
        }

        Material Mal(string golge, System.Action<Material> ayar = null)
        {
            var m = new Material(DunyaIsigi.Golge(golge)) { hideFlags = HideFlags.DontSave, name = golge };
            ayar?.Invoke(m); _uretilen.Add(m); return m;
        }

        void KurIc(DunyaPaketi paket, int bolum, TrackPath yol, IReadOnlyList<string> parcalar)
        {
            var b = Bolum = paket.Bolum(bolum); BolumNo = bolum;
            Zemin = new DunyaZemin(yol, parcalar, b);
            _isik = new DunyaIsigi(b, b.Hamlar.Length > 0);
            _mNesne = Mal("DunyaNesne", m => m.enableInstancing = true);
            _mBitki = Mal("DunyaNesne", m => { m.enableInstancing = true; m.EnableKeyword("_RUZGAR"); });
            _mZemin = Mal("DunyaNesne", m => { m.EnableKeyword("_ZEMIN"); m.SetFloat("_Cull", (float)CullMode.Back); });
            _mCizgi = Mal("DunyaNesne", m => { m.SetFloat("_Kay", -2f); m.renderQueue = (int)RenderQueue.Geometry + 5; });
            _mIz = Mal("DunyaNesne", m => { m.SetFloat("_Kay", -1f); m.renderQueue = (int)RenderQueue.Geometry + 3; });
            _mNeon = Mal("DunyaParlak", m => m.SetFloat("_Carp", 2.4f));
            _mTopla = Mal("DunyaParlak", m => { m.EnableKeyword("_TOPLAMALI"); m.SetFloat("_Kay2", (float)BlendMode.One); m.SetFloat("_Hed", (float)BlendMode.One); m.SetFloat("_Yaz", 0f); m.SetFloat("_Kay", -5f); m.renderQueue = (int)RenderQueue.Transparent; });

            _mYol = Mal("DunyaYol", m => Zemin.Yuzey.Ayarla(m, b, paket.Anahtar));

            var zk = Kok("Zemin");
            Zemin.Kur((m, k) => { if (m == null) return; _uretilen.Add(m); Cizici(zk, m.name, m, k == 0 ? _mZemin : k == 5 ? _mYol : k == 1 ? _mCizgi : k == 2 ? _mNeon : k == 3 ? _mTopla : _mIz, false, k == 0 || k == 5); });
            NesneleriKur(paket, b);
            KutulariKur(b);
            GokKur(paket, b);
            if (b.SuY > -50f) SuKur(b);
            Canlandir(0f, 0f);
        }

        Transform Kok(string ad) { var t = new GameObject(ad).transform; t.SetParent(transform, false); return t; }

        static MeshRenderer Cizici(Transform ebeveyn, string ad, Mesh m, Material mat, bool golgeVer, bool golgeAl)
        {
            var go = new GameObject(ad); go.transform.SetParent(ebeveyn, false);
            go.AddComponent<MeshFilter>().sharedMesh = m;
            var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = mat;
            r.shadowCastingMode = golgeVer ? ShadowCastingMode.On : ShadowCastingMode.Off; r.receiveShadows = golgeAl;
            r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion; r.allowOcclusionWhenDynamic = false;
            return r;
        }

        static readonly System.Text.RegularExpressions.Regex Bitki = new System.Text.RegularExpressions.Regex(
            @"/(?!cam_(tup|pasaj|durak|ust)|saksi|kaktus|tabela|agacli|agac_ev)[a-z_]*(agac|palmiye|palm|ladin|mese|cinar|selvi|kavak|akca|ihlamur|sogut|cali|cam_|kiyi_cami|koru_|yamac_cam|kaya_camli|egik_cam|sazlik|bambu|egrelti|bugday|aycicegi|lavanta|bayrak|flama|tree|bush|pine)");
        static readonly System.Text.RegularExpressions.Regex UstGecit = new System.Text.RegularExpressions.Regex(@"/(?!start|tribun|crane|ferris|yacht|kristal_kemer|kizil_kemer)[a-z_]*(tak|kapi|kemer|kopru|gecit|halka|iskele)");

        /// <summary>
        /// Yolun üstünden geçen yapılar hızı en çok hissettiren şeydir. Bölümde az varsa, dünyanın kendi yapıları düz yerlere de konur
        /// (birbirine en az 95 m; ayaklarının yeri boşsa).
        /// </summary>
        List<DunyaNesne> UstGecitler(DunyaPaketi paket, DunyaBolum b)
        {
            var l = new List<DunyaNesne>(); var aday = new List<int>(); var dolu = new List<float>(); var yan = new List<Vector3>();
            for (int i = 0; i < paket.ModelSayisi; i++)
            {
                if (!UstGecit.IsMatch(paket.ModelAdi(i))) continue; var g = paket.Model(i).Boyut;
                if (g.x >= 18f && g.x <= 33f && g.z <= 7.5f && g.y >= 6.5f && g.y < 16f) aday.Add(i);
            }
            foreach (var o in b.Nesneler)
            {
                var g = paket.Model(o.Model).Boyut; var y = Zemin.EnYakin(o.Konum.x, o.Konum.z);
                if (y.D < 3f && g.x > 14f && g.y > 5f) dolu.Add(y.S); else if (y.D < 22f && g.y > 1.2f) yan.Add(new Vector3(o.Konum.x, o.Konum.z, Mathf.Max(g.x, g.z) * .5f * o.Olcek.x));
            }
            dolu.Add(DunyaZemin.StartCizgisi); dolu.Add(Zemin.Toplam);
            bool Bos(Vector3 p) { foreach (var q in yan) { float dx = q.x - p.x, dz = q.y - p.z, r = q.z + 1.1f; if (dx * dx + dz * dz < r * r) return false; } return true; }
            int n = BolumNo;
            for (float s = 95f; aday.Count > 0 && s < Zemin.Toplam - 60f; s += 6f)
            {
                bool yakin = false; foreach (float d in dolu) yakin |= Mathf.Abs(d - s) < 95f; if (yakin) continue;
                bool duz = true; for (float u = -14f; u <= 14f; u += 7f) { var q = Zemin.At(s + u); duz &= Mathf.Abs(q.Egri) < .004f && q.Tur != (int)Game.ShapeKind.Ramp && q.Tur != (int)Game.ShapeKind.Bump && q.Hw > 7f; } if (!duz) continue;
                int m = aday[n % aday.Count]; var g = paket.Model(m).Boyut; float a = g.x * .5f - .8f; if (a < 9.6f) { n++; continue; }
                if (!Bos(Zemin.Nokta(s, a)) || !Bos(Zemin.Nokta(s, -a))) continue;
                var ileri = Zemin.Nokta(s + 1f, 0f) - Zemin.Nokta(s, 0f); ileri.y = 0f; var k = Zemin.Nokta(s, 0f); k.y -= .05f;
                l.Add(new DunyaNesne { Model = m, Konum = k, Donus = Quaternion.LookRotation(ileri), Olcek = Vector3.one, Faz = n * .37f }); dolu.Add(s); n++;
            }
            foreach (float d in dolu) if (d < Zemin.Toplam) UstYerler.Add(d); UstYerler.Sort();
            return l;
        }

        void NesneleriKur(DunyaPaketi paket, DunyaBolum b)
        {
            var kok = Kok("Nesneler");
            foreach (var o in b.Nesneler) if (o.Tur == 4) paket.Model(o.Model, true);   // oyulacak dağlar önce, okunur açılır
            var hepsi = new List<DunyaNesne>(b.Nesneler); hepsi.AddRange(UstGecitler(paket, b));
            // bu iki kaya kemerinin ayakları yolun üstüne sarkıyor: yolu aşan kopyaları büyür, dış şeritteki arabanın da üstü açık kalır
            for (int i = 0; i < hepsi.Count; i++)
            {
                var h = hepsi[i]; string ad = paket.ModelAdi(h.Model); if (!ad.EndsWith("/kristal_kemer") && !ad.EndsWith("/kizil_kemer") || Zemin.EnYakin(h.Konum.x, h.Konum.z).D > 3f) continue;
                h.Olcek = Vector3.Scale(h.Olcek, new Vector3(1.4f, 1.35f, 1.2f)); hepsi[i] = h;
            }
            foreach (var o in hepsi)
            {
                var m = paket.Model(o.Model); NesneSayisi++; var malzeme = m.Parcalar.Length == 1 && Bitki.IsMatch(m.Ad) ? _mBitki : _mNesne;   // çok parçalıda rüzgâr parçaları ayırır (direk eğilir, bayrak kalır)
                float boy = Mathf.Max(m.Boyut.x * Mathf.Abs(o.Olcek.x), Mathf.Max(m.Boyut.y * Mathf.Abs(o.Olcek.y), m.Boyut.z * Mathf.Abs(o.Olcek.z)));
                int kat = boy < 1.3f ? KatmanUfak : boy < 3.5f ? KatmanKucuk : boy < 9f ? KatmanOrta : boy < 26f ? KatmanBuyuk : 0;
                var yk = Zemin.EnYakin(o.Konum.x, o.Konum.z); bool golge = boy > .7f && boy < 200f && yk.D - yk.Hw < 48f;   // uzaktaki dev kütleler alçak güneşte bütün yolu karartmasın
                Transform t = null;
                if (m.Parcalar.Length > 1) { t = new GameObject(m.Ad).transform; t.SetParent(kok, false); }
                foreach (var p in m.Parcalar)
                {
                    var mesh = p.Mesh;
                    if (o.Tur == 4) mesh = Oy(mesh, o);
                    var r = Cizici(t != null ? t : kok, t != null ? p.Ad : m.Ad, mesh, malzeme, golge, true);
                    r.gameObject.layer = kat;
                    if (t == null) t = r.transform; else r.transform.localPosition = p.Pivot;
                    if (p.Hareket != 0 && p.Surekli) _oynak.Add(new Oynak { T = r.transform, P = p, Faz = o.Faz, Yer = o.Konum });
                }
                if (m.Parcalar.Length == 1 && m.Parcalar[0].Pivot != Vector3.zero) { var p = m.Parcalar[0].Pivot; t.localPosition = o.Konum + o.Donus * Vector3.Scale(p, o.Olcek); }
                else t.localPosition = o.Konum;
                t.localRotation = o.Donus; t.localScale = o.Olcek;
                if (o.Tur >= 1 && o.Tur <= 3) _canli.Add(new Canli { T = t, Tur = o.Tur, Bas = o.Konum, N = o });
            }
        }

        /// <summary>Eteği yola uzanan dağın kopyası: yolun çevresi oyulur.</summary>
        Mesh Oy(Mesh m, DunyaNesne o)
        {
            if (!m.isReadable) return m;
            var v = m.vertices; var M = Matrix4x4.TRS(o.Konum, o.Donus, o.Olcek); var ters = M.inverse;
            for (int i = 0; i < v.Length; i++) v[i] = M.MultiplyPoint3x4(v[i]);
            if (!Zemin.YoluAc(v)) return m;
            for (int i = 0; i < v.Length; i++) v[i] = ters.MultiplyPoint3x4(v[i]);
            var k = Instantiate(m); k.name = m.name + "_oyuk"; k.hideFlags = HideFlags.DontSave; k.vertices = v; k.RecalculateBounds(); _uretilen.Add(k);
            return k;
        }

        void KutulariKur(DunyaBolum b)
        {
            if (b.Kutular.Length == 0) return;
            var o = new DunyaOrgu(); var c = new Vector3[8];
            foreach (var k in b.Kutular)
            {
                var q = Quaternion.Euler(0f, k.Yaw * Mathf.Rad2Deg, 0f); var h = k.Boyut * .5f;
                for (int i = 0; i < 8; i++) c[i] = k.Konum + q * new Vector3((i & 1) == 0 ? -h.x : h.x, (i & 2) == 0 ? -h.y : h.y, (i & 4) == 0 ? -h.z : h.z);
                o.Dort(c[2], c[3], c[6], c[7], k.Renk);
                foreach (var f in new[] { new[] { 0, 1, 2, 3 }, new[] { 5, 4, 7, 6 }, new[] { 4, 0, 6, 2 }, new[] { 1, 5, 3, 7 } }) o.Dort(c[f[0]], c[f[1]], c[f[2]], c[f[3]], k.Renk, 0, false);
            }
            var m = o.Bitir("Temeller"); _uretilen.Add(m); Cizici(transform, "Temeller", m, _mNesne, true, true);
        }

        void GokKur(DunyaPaketi paket, DunyaBolum b)
        {
            _gok = Cizici(transform, "Gok", Kure(), Mal("DunyaGok"), false, false).transform;
            _bulut = Kok("Bulutlar");
            if (b.Hamlar.Length > 0)
            {
                foreach (var h in b.Hamlar)
                {
                    float en = 1e-4f; foreach (var c in h.Renk) en = Mathf.Max(en, Mathf.Max(c.r, Mathf.Max(c.g, c.b)));
                    var v = new DunyaKose[h.Kose.Length]; var ix = new int[v.Length];
                    for (int i = 0; i < v.Length; i++) { var c = h.Renk[i]; v[i] = new DunyaKose { Konum = h.Kose[i], Ny = 127, Golge = 127, Renk = new Color(c.r / en, c.g / en, c.b / en, 1f).gamma }; ix[i] = i; }
                    var m = DunyaKose.Kur("Kubbe", v, v.Length, ix, ix.Length, false); _uretilen.Add(m);
                    var mat = Mal("DunyaParlak", q =>
                    {
                        q.SetFloat("_Carp", en); q.SetFloat("_Sisli", 0f);
                        if (h.Huzme) { q.EnableKeyword("_TOPLAMALI"); q.SetFloat("_Kay2", (float)BlendMode.One); q.SetFloat("_Hed", (float)BlendMode.One); q.SetFloat("_Yaz", 0f); q.renderQueue = (int)RenderQueue.Transparent - 10; }
                        else q.renderQueue = (int)RenderQueue.Geometry + 470;
                    });
                    Cizici(_bulut, "Kubbe", m, mat, false, false);
                }
                return;
            }
            var mb = Mal("DunyaBulut");
            foreach (var o in b.Bulutlar)
                foreach (var p in paket.Model(o.Model).Parcalar)
                {
                    var t = Cizici(_bulut, "Bulut", p.Mesh, mb, false, false).transform;
                    t.localPosition = o.Konum; t.localRotation = o.Donus; t.localScale = o.Olcek;
                }
        }

        Mesh Kure()
        {
            const int A = 32, E = 14; var v = new Vector3[(A + 1) * (E + 1)]; var t = new int[A * E * 6]; int k = 0;
            for (int e = 0; e <= E; e++) for (int a = 0; a <= A; a++)
            { float x = a * 2f * Mathf.PI / A, y = Mathf.Lerp(-Mathf.PI / 2f, Mathf.PI / 2f, e / (float)E); v[e * (A + 1) + a] = new Vector3(Mathf.Sin(x) * Mathf.Cos(y), Mathf.Sin(y), Mathf.Cos(x) * Mathf.Cos(y)); }
            for (int e = 0; e < E; e++) for (int a = 0; a < A; a++) { int i = e * (A + 1) + a; t[k++] = i; t[k++] = i + A + 1; t[k++] = i + 1; t[k++] = i + 1; t[k++] = i + A + 1; t[k++] = i + A + 2; }
            var m = new Mesh { name = "Kubbe", hideFlags = HideFlags.DontSave, vertices = v, triangles = t }; m.bounds = new Bounds(Vector3.zero, Vector3.one * 1e5f); _uretilen.Add(m); return m;
        }

        void SuKur(DunyaBolum b)
        {
            _kiyi = Zemin.KiyiDokusu(out var yer);
            Shader.SetGlobalTexture("_DnKiyi", _kiyi); Shader.SetGlobalVector("_DnKiyiYer", yer);
            Zemin.Sinir(out float x0, out float x1, out float z0, out float z1); const int N = 180; var r = new System.Random(5);
            float ox = (x0 + x1) / 2f, oz = (z0 + z1) / 2f, c = Mathf.Max(5.2f, Mathf.Max(x1 - x0, z1 - z0) / N * 1.05f);
            float Q(int i) { float u = i / (float)N * 2f - 1f, a = Mathf.Abs(u) * N / 2f * c, f = N / 2f * c * .59f, t = Mathf.Max(0f, a - f); return Mathf.Sign(u) * (a + t * t * .06f); }
            var v = new Vector3[(N + 1) * (N + 1)]; var ix = new int[N * N * 6]; int k = 0;
            for (int j = 0; j <= N; j++) for (int i = 0; i <= N; i++) v[j * (N + 1) + i] = new Vector3(ox + Q(i) + ((float)r.NextDouble() - .5f) * c * .75f, b.SuY, oz + Q(j) + ((float)r.NextDouble() - .5f) * c * .75f);
            for (int j = 0; j < N; j++) for (int i = 0; i < N; i++)
            {
                int a = j * (N + 1) + i, d = a + N + 1; var f = r.Next(2) == 0 ? new[] { a, d, a + 1, a + 1, d, d + 1 } : new[] { a, d, d + 1, a, d + 1, a + 1 };
                foreach (int q in f) ix[k++] = q;
            }
            var m = new Mesh { name = "Su", indexFormat = IndexFormat.UInt32, hideFlags = HideFlags.DontSave }; m.vertices = v; m.triangles = ix; m.UploadMeshData(true); _uretilen.Add(m);
            Cizici(transform, "Su", m, Mal("DunyaSu"), false, true);
        }

        // ---- her kare --------------------------------------------------------------

        /// <summary>Kamera ayarı: uzak manzara görünür, küçük nesneler boyuna göre gizlenir.</summary>
        public void KamerayaBagla(Camera c)
        {
            Kamera = c;
            if (c == null) return;
            c.farClipPlane = 4200f; c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = Color.black;
            var u = new float[32];
            for (int i = 0; i < KatmanUzaklik.Length; i++) u[KatmanUfak + i] = KatmanUzaklik[i];
            c.layerCullDistances = u;
            if (_hava == null) _hava = DunyaHava.Kur(transform, Bolum, c.transform);
            Parilti.Bagla(c, Bolum.Gunes);
        }

        void LateUpdate() => Canlandir(Time.time, Time.deltaTime);

        public void Canlandir(float t, float dt)
        {
            var kam = Kamera != null ? Kamera.transform.position : Vector3.zero;
            if (_bulut != null) { _bulut.position = kam; _bulut.rotation = Quaternion.Euler(0f, -t * .0022f * Mathf.Rad2Deg, 0f); }
            for (int i = 0; i < _oynak.Count; i++)
            {
                var o = _oynak[i]; var p = o.P;
                if (dt > 0f && (o.Yer - kam).sqrMagnitude > 220f * 220f) continue;
                float s = Mathf.Sin((t * p.Hiz + o.Faz) * 6.283f);
                switch (p.Hareket)
                {
                    case 1: o.T.localRotation = Quaternion.AngleAxis(t * p.Miktar + o.Faz * 40f, p.Eksen); break;
                    case 2: o.T.localRotation = Quaternion.AngleAxis(s * p.Miktar, p.Eksen); break;
                    case 3: o.T.localRotation = Quaternion.AngleAxis((.5f + .5f * s) * p.Miktar, p.Eksen); break;
                    case 4: o.T.localPosition = p.Pivot + p.Eksen * (s * p.Miktar / 1000f); break;
                    case 5: o.T.localScale = Vector3.one * (1f + s * (p.Miktar > 2f ? p.Miktar / 100f : p.Miktar)); break;
                    case 6: { float q = 1f + .05f * Mathf.Sin(t * 9f + o.Faz * 7f); o.T.localScale = new Vector3(q, 1f + .02f * Mathf.Sin(t * 13f), q); break; }
                }
            }
            for (int i = 0; i < _canli.Count; i++)
            {
                var c = _canli[i]; var n = c.N;
                if (c.Tur == 1) c.T.localPosition = c.Bas + new Vector3(-t * .5f, Mathf.Sin(t * .25f + n.E0 * 2f) * 2.2f, 0f);
                else if (c.Tur == 3) c.T.localPosition = c.Bas + new Vector3(n.E0, 0f, n.E1) * t + Vector3.up * (.4f * Mathf.Sin(t * .6f));
                else
                {
                    float a = t * .42f + n.E0 * .5f + n.E5 * 6f;
                    c.T.localPosition = new Vector3(n.E1 - Mathf.Cos(a) * n.E4 * 1.6f, n.E3 + Mathf.Sin(t * .7f + n.E0) * 1.1f, n.E2 + Mathf.Sin(a) * n.E4);
                    c.T.localRotation = Quaternion.Euler(0f, a * Mathf.Rad2Deg, 0f) * Quaternion.Euler(0f, 0f, -.28f * Mathf.Rad2Deg);
                }
            }
        }

        void OnDestroy() => Temizle();

        /// <summary>Üretilen mesh ve malzemeleri bırakır (düzenleyicide OnDestroy çağrılmadığı için araçlar elle çağırır).</summary>
        public void Temizle()
        {
            _isik?.Dispose(); _isik = null; DunyaPaketi.Yok(_kiyi);
            foreach (var o in _uretilen) DunyaPaketi.Yok(o);
            _uretilen.Clear();
        }
    }
}
