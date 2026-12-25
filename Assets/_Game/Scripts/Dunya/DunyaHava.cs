using UnityEngine;
using UnityEngine.Rendering;

namespace ApexBrake.Dunya
{
    /// <summary>
    /// Kameranın çevresindeki tanecik kutusu: dünyanın havası (kar, yağmur, kum, yaprak, kor, toz) ya da hız çizgileri. Yalnız görüntüdür;
    /// yarışı etkilemez. Bütün hareket gölgelendiricidedir, burada kare başına birkaç sayı verilir.
    /// </summary>
    public sealed class DunyaHava : MonoBehaviour
    {
        Material _m; Mesh _mesh; MeshRenderer _r; Transform _kam; Vector3 _kutu, _once; float _yukari, _opak; bool _ilk = true; Vector3 _hiz;
        static readonly int Merkez = Shader.PropertyToID("_HvMerkez"), KamHiz = Shader.PropertyToID("_HvKamHiz"), Renk = Shader.PropertyToID("_HvRenk");
        Color _renk;

        /// <summary>Görünürlük (0..1); 0'da çizilmez.</summary>
        public float Opak { get => _opak; set { value = Mathf.Clamp01(value); if (Mathf.Approximately(value, _opak)) return; _opak = value; _r.enabled = value > .01f; _m.SetVector(Renk, new Vector4(_renk.r, _renk.g, _renk.b, _renk.a * value)); } }

        static DunyaHava Yap(Transform ebeveyn, string ad, Transform kamera, int adet, Vector3 kutu, float yukari, Vector3 ruzgar, Vector4 boy, Color renk, Color renk2, Vector3 tur)
        {
            var go = new GameObject(ad); go.transform.SetParent(ebeveyn, false); var h = go.AddComponent<DunyaHava>();
            var r = new System.Random(ad.GetHashCode() & 0xffff); var v = new Vector3[adet * 4]; var u = new Vector2[v.Length]; var u2 = new Vector2[v.Length]; var ix = new int[adet * 6];
            for (int i = 0; i < adet; i++)
            {
                var p = new Vector3((float)r.NextDouble(), (float)r.NextDouble(), (float)r.NextDouble()); var q = new Vector2((float)r.NextDouble(), (float)r.NextDouble());
                for (int k = 0; k < 4; k++) { v[i * 4 + k] = p; u[i * 4 + k] = new Vector2((k & 1) * 2 - 1, (k & 2) - 1); u2[i * 4 + k] = q; }
                ix[i * 6] = i * 4; ix[i * 6 + 1] = i * 4 + 2; ix[i * 6 + 2] = i * 4 + 1; ix[i * 6 + 3] = i * 4 + 1; ix[i * 6 + 4] = i * 4 + 2; ix[i * 6 + 5] = i * 4 + 3;
            }
            var m = new Mesh { name = ad, hideFlags = HideFlags.DontSave, vertices = v, uv = u, uv2 = u2, triangles = ix }; m.bounds = new Bounds(Vector3.zero, Vector3.one * 1e5f); m.UploadMeshData(true);
            var mat = new Material(DunyaIsigi.Golge("DunyaHava")) { hideFlags = HideFlags.DontSave, name = ad };
            mat.SetVector("_HvKutu", kutu); mat.SetVector("_HvRuzgar", ruzgar); mat.SetVector("_HvBoy", boy); mat.SetVector("_HvTur", tur); mat.SetVector("_HvRenk2", new Vector4(renk2.r, renk2.g, renk2.b, 1f));
            go.AddComponent<MeshFilter>().sharedMesh = m; var c = go.AddComponent<MeshRenderer>(); c.sharedMaterial = mat; c.shadowCastingMode = ShadowCastingMode.Off; c.receiveShadows = false; c.lightProbeUsage = LightProbeUsage.Off; c.reflectionProbeUsage = ReflectionProbeUsage.Off; c.enabled = false;
            h._m = mat; h._mesh = m; h._r = c; h._kam = kamera; h._kutu = kutu; h._yukari = yukari; h._renk = renk; return h;
        }

        /// <summary>Bölümün havası; yoksa null.</summary>
        public static DunyaHava Kur(Transform ebeveyn, DunyaBolum b, Transform kamera)
        {
            Color L(int x) => new Color(((x >> 16) & 255) / 255f, ((x >> 8) & 255) / 255f, (x & 255) / 255f).linear; Color A(Color c, float a) { c.a = a; return c; }
            DunyaHava h; var toz = Color.Lerp(b.Toz, Color.white, .25f);
            switch (b.Hava)
            {
                case "snow": h = Yap(ebeveyn, "Kar", kamera, 280, new Vector3(24f, 13f, 34f), 1.5f, new Vector3(1.3f + 3f * b.Tipi, -1.7f, .7f), new Vector4(.075f, .075f, .010f, .25f), A(Color.white, .95f), Color.white, Vector3.zero); break;
                case "rain": h = Yap(ebeveyn, "Yagmur", kamera, 260, new Vector3(20f, 13f, 28f), 2f, new Vector3(1f, -15f, .4f), new Vector4(.020f, .10f, .022f, 0f), A(L(0xc4d6ee), .42f), L(0xdfeaf8), Vector3.zero); break;
                case "sand": h = Yap(ebeveyn, "Kum", kamera, 210, new Vector3(28f, 6f, 36f), .4f, new Vector3(6.5f, .15f, 2.2f), new Vector4(.05f, .05f, .018f, .35f), A(toz, .55f), toz, Vector3.zero); break;
                case "leaf": h = Yap(ebeveyn, "Yaprak", kamera, 44, new Vector3(28f, 9f, 38f), 1.5f, new Vector3(1.9f, -.8f, .6f), new Vector4(.13f, .20f, 0f, .5f), A(L(0xd8932b), 1f), L(0x9db13a), new Vector3(1f, 0f, 0f)); break;
                case "ember": h = Yap(ebeveyn, "Kor", kamera, 120, new Vector3(26f, 10f, 36f), 1f, new Vector3(.9f, 1.5f, .4f), new Vector4(.055f, .055f, .006f, .5f), A(new Color(1.6f, .42f, .06f), 1f), new Color(1.8f, .75f, .15f), new Vector3(0f, 1f, 0f)); break;
                case "spark": h = Yap(ebeveyn, "Isilti", kamera, 90, new Vector3(24f, 9f, 34f), 1f, new Vector3(.25f, .12f, .1f), new Vector4(.04f, .04f, .003f, .6f), A(new Color(.75f, .85f, 1f), .7f), new Color(1f, .8f, .45f), new Vector3(0f, 1f, 0f)); break;
                default: return null;
            }
            h.Opak = 1f; return h;
        }

        /// <summary>Hız çizgileri: yol kıyısında havada duran, hızla uzayan ince ışıklar.</summary>
        public static DunyaHava Cizgi(Transform ebeveyn, Transform kamera) =>
            Yap(ebeveyn, "HizCizgileri", kamera, 90, new Vector3(26f, 11f, 60f), 2.2f, Vector3.zero, new Vector4(.028f, .1f, .085f, 0f), new Color(1f, 1f, 1f, .30f), new Color(1f, .86f, .62f), new Vector3(0f, 1f, 3.4f));

        void LateUpdate()
        {
            if (_kam == null || _m == null) return;
            float dt = Time.deltaTime; var p = _kam.position; if (_ilk) { _once = p; _ilk = false; }
            var v = dt > 1e-4f ? (p - _once) / dt : _hiz; if (v.sqrMagnitude > 100f * 100f) v = Vector3.zero; _once = p; _hiz = Vector3.Lerp(_hiz, v, 1f - Mathf.Exp(-dt * 12f));
            var ileri = _kam.forward; ileri.y = 0f; ileri.Normalize();
            _m.SetVector(Merkez, p + ileri * (Mathf.Min(_kutu.x, _kutu.z) * .5f - 3f) + Vector3.up * _yukari); _m.SetVector(KamHiz, _hiz);
        }

        void OnDestroy() { DunyaPaketi.Yok(_m); DunyaPaketi.Yok(_mesh); }
    }
}
