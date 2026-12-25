using UnityEngine;
using UnityEngine.Rendering;
using ApexBrake.Racing;
using ApexBrake.Track;

namespace ApexBrake.Dunya
{
    /// <summary>
    /// Oyuncunun bu bölümdeki en iyi yarışı, yolda önünde giden kısa bir ışık olarak: o yarışta o anda neredeydiyse orada parlar, kuyruğu geldiği
    /// çizgiyi gösterir. Kayıt yoksa görünmez. Yalnız sunumdur.
    /// </summary>
    [DefaultExecutionOrder(150)]
    public sealed class KendiIz : MonoBehaviour
    {
        const int Dilim = 20; const float Kuyruk = 26f, En = .20f;
        static readonly Color Renk = new Color(.35f, .85f, 1f);

        RaceManager _race; TrackBuilder _track; RaceSession _oturum; IzKaydi _iz; Mesh _m; Material _mat; MeshRenderer _r; float _guc;
        readonly DunyaKose[] _v = new DunyaKose[(Dilim + 1) * 3];
        /// <summary>İzin şu anki yeri (m); görünmüyorsa −1.</summary>
        public float Bas { get; private set; } = -1f;

        public void Bagla(RaceManager race, TrackBuilder track, RaceSession oturum)
        {
            if (_race != race) { if (_race != null) _race.Restarted -= Oku; _race = race; if (_race != null) _race.Restarted += Oku; }
            _track = track; _oturum = oturum; Oku();
        }

        void Oku() { _iz = _oturum != null && !_oturum.DailyTrack.HasValue && _track != null ? IzKaydi.Oku(_track.world, _track.level) : null; }

        // yarış saati fizik adımıyla ilerler; görüntü, arabalar gibi iki adımın arasını doldurur
        float An() => _race.Player.Finished ? _race.ElapsedTime : Mathf.Max(0f, _race.ElapsedTime + Mathf.Clamp(Time.time - Time.fixedTime, 0f, Time.fixedDeltaTime) - Time.fixedDeltaTime);

        void LateUpdate()
        {
            float d = 0f; bool var = _iz != null && _race != null && _race.State == RaceState.Racing && _race.Racers.Count > 0 && _iz.Yer(An(), out d, out _);
            _guc = Mathf.MoveTowards(_guc, var ? 1f : 0f, Time.deltaTime * 2f); if (var) Bas = d; if (_guc <= 0f || _track.Path == null) { Bas = -1f; if (_r != null) _r.enabled = false; return; }
            if (_m == null) Kur();
            _r.enabled = true; float son = Mathf.Max(0f, Bas - Kuyruk);
            for (int i = 0; i <= Dilim; i++)
            {
                float k = i / (float)Dilim, s = Mathf.Lerp(son, Bas, k), p = k * k * _guc * (1f - Mathf.SmoothStep(.92f, 1f, k)), e = En * (.35f + .65f * k), yan = _iz.YanAt(s);
                for (int j = 0; j < 3; j++) { var n = _track.Path.PointAt(s, yan + (j - 1) * e); n.y += .07f; float g = j == 1 ? p : 0f; _v[i * 3 + j] = new DunyaKose { Konum = n, Ny = 127, Golge = 127, Renk = new Color(Renk.r * g, Renk.g * g, Renk.b * g, 1f) }; }
            }
            _m.SetVertexBufferData(_v, 0, 0, _v.Length, 0, MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontRecalculateBounds);
        }

        void Kur()
        {
            var ix = new int[Dilim * 12]; int q = 0;
            for (int i = 0; i < Dilim; i++) for (int j = 0; j < 2; j++) { int a = i * 3 + j; ix[q++] = a; ix[q++] = a + 3; ix[q++] = a + 1; ix[q++] = a + 1; ix[q++] = a + 3; ix[q++] = a + 4; }
            _m = DunyaKose.Kur("KendiIz", _v, _v.Length, ix, ix.Length, true); _m.MarkDynamic(); _m.bounds = new Bounds(Vector3.zero, Vector3.one * 1e5f);
            _mat = new Material(DunyaIsigi.Golge("DunyaParlak")) { hideFlags = HideFlags.DontSave }; _mat.EnableKeyword("_TOPLAMALI"); _mat.SetFloat("_Carp", 1.6f);
            _mat.SetFloat("_Kay2", (float)BlendMode.One); _mat.SetFloat("_Hed", (float)BlendMode.One); _mat.SetFloat("_Yaz", 0f); _mat.SetFloat("_Kay", -7f); _mat.renderQueue = (int)RenderQueue.Transparent + 2;
            var go = new GameObject("KendiIz"); go.AddComponent<MeshFilter>().sharedMesh = _m; _r = go.AddComponent<MeshRenderer>(); _r.sharedMaterial = _mat;
            _r.shadowCastingMode = ShadowCastingMode.Off; _r.receiveShadows = false; _r.lightProbeUsage = LightProbeUsage.Off; _r.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }

        void OnDestroy() { if (_race != null) _race.Restarted -= Oku; DunyaPaketi.Yok(_m); DunyaPaketi.Yok(_mat); if (_r != null) Destroy(_r.gameObject); }
    }
}
