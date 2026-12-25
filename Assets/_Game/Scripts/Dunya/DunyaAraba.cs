using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using ApexBrake.Racing;
using ApexBrake.Track;

namespace ApexBrake.Dunya
{
    /// <summary>
    /// Dünyanın kendi arabasını fizik aracına giydirir ve ışıklarını sürer: ön far hep yanar (modeline göre beyaz ya da sarı), arka lamba
    /// kısık kırmızıdır ve frende parlar; ikisi de yola ışık düşürür. Yoldan çıkan aracın gövdesi görünen zemine kaldırılır. Fizik değişmez.
    /// </summary>
    [DefaultExecutionOrder(20)]
    public sealed class DunyaAraba : MonoBehaviour
    {
        const float YolYama = 30f;
        /// <summary>Bütün arabaların ortak ölçeği (model metre cinsinden, biraz geniş çizilmiş): genişlik ≈ 2 m, boy 3,6–4,8 m.</summary>
        public const float Olcek = .92f;

        VehicleMotor _motor; VehicleTelemetry _tel; RacerEntry _yarisci;
        DunyaSahnesi _sahne;
        Material _mGovde, _mOn, _mArka, _mHale, _mYolOn, _mYolArka;
        Transform _yol; Renderer _rYolOn, _rYolArka; SkinWheels _teker4; BodySway _salinim; float _kalk;
        readonly List<Object> _uretilen = new List<Object>();
        float _fren, _uygulanan = -1f, _far = 1f; readonly List<Transform> _teker = new List<Transform>(); float _tekerR = .35f;

        /// <summary>Frenin görünen parlaklığı (0..1).</summary>
        public float Fren => _fren;

        public static DunyaAraba Giydir(RacerEntry e, DunyaPaketi paket, int araba, DunyaSahnesi sahne)
        {
            var motor = e.Motor; var bilgi = paket.Arabalar[araba]; var model = paket.Araba(araba);
            var a = motor.GetComponent<DunyaAraba>();
            if (a == null) a = motor.gameObject.AddComponent<DunyaAraba>(); else a.Temizle();
            a._motor = motor; a._tel = motor.GetComponent<VehicleTelemetry>(); a._yarisci = e; a._sahne = sahne; a._far = sahne != null ? Mathf.Min(1f, sahne.Bolum.Far) : 1f;

            var hc = a.BoyaKur(bilgi);
            // CarSkin bir örnek nesneden kopyalar: parçalar burada kurulur, giydirmeden sonra silinir.
            var ornek = new GameObject(bilgi.Anahtar);
            a.ParcaKur(ornek.transform, model);
            var skin = CarSkin.ApplyScaled(motor, ornek, Olcek);
            DunyaPaketi.Yok(ornek);
            foreach (var t in motor.GetComponentsInChildren<Transform>(true)) if ((t.name == "BrakeLightL" || t.name == "BrakeLightR") && t.TryGetComponent<Renderer>(out var kutu)) kutu.enabled = false;

            a._teker4 = motor.GetComponent<SkinWheels>(); a._salinim = motor.GetComponent<BodySway>(); if (a._salinim == null) a._salinim = motor.gameObject.AddComponent<BodySway>();
            a._salinim.Bind(a._teker4); a._kalk = 0f;
            float en = 0f, boy = 0f; foreach (var p in model.Parcalar) if (!CarSkin.IsTire(p.Ad)) { var b = p.Mesh.bounds; en = Mathf.Max(en, Mathf.Abs(b.center.x + p.Pivot.x) + b.extents.x); boy = Mathf.Max(boy, Mathf.Abs(b.center.z + p.Pivot.z) + b.extents.z); }
            motor.FitBody(en * 2f * Olcek * .94f, boy * 2f * Olcek * .97f);
            a.HaleKur(skin.transform, model, hc);
            a.YolIsigiKur(bilgi);
            a.IzKur(skin.transform, model);
            a._uygulanan = -1f; a.LateUpdate();
            return a;
        }

        /// <summary>Garaj vitrini: fizik aracı olmadan arabanın kendisi. Işığı ve tekerleri <see cref="FrenIsigi"/> ile <see cref="TekerDondur"/> sürer.</summary>
        public static DunyaAraba Vitrin(Transform ebeveyn, DunyaPaketi paket, int araba, float far)
        {
            var bilgi = paket.Arabalar[araba]; var model = paket.Araba(araba); var go = new GameObject("Vitrin_" + bilgi.Anahtar); go.transform.SetParent(ebeveyn, false);
            var a = go.AddComponent<DunyaAraba>(); a._far = Mathf.Min(1f, far); a._tekerR = Mathf.Max(.1f, bilgi.TekerYaricapi); var hc = a.BoyaKur(bilgi); a.ParcaKur(go.transform, model);
            foreach (Transform t in go.transform) if (CarSkin.IsTire(t.name)) a._teker.Add(t);
            a.HaleKur(go.transform, model, hc); a.FrenIsigi(0f); return a;
        }

        /// <summary>Tekerleri alınan yola göre çevirir (m); ön tekerler hafif kırıktır.</summary>
        public void TekerDondur(float yol) { foreach (var t in _teker) t.localRotation = Quaternion.Euler(0f, t.localPosition.z > 0f ? 14f : 0f, 0f) * Quaternion.Euler(yol / _tekerR * Mathf.Rad2Deg, 0f, 0f); }

        Vector4 BoyaKur(DunyaArabaBilgi bilgi)
        {
            var hc = bilgi.SariFar ? new Vector4(1f, .60f, .12f, 0f) * 3.4f : new Vector4(.86f, .95f, 1.10f, 0f) * 3.0f;
            _mGovde = Mal("DunyaNesne", m => { m.EnableKeyword("_ARABA"); m.SetFloat("_Cull", (float)CullMode.Off); });
            _mOn = Mal("DunyaParlak", m => { m.SetVector("_Renk", hc); m.SetFloat("_Sisli", 1f); });
            _mArka = Mal("DunyaParlak", m => m.SetFloat("_Sisli", 1f)); return hc;
        }

        void ParcaKur(Transform kok, DunyaModel model)
        {
            foreach (var p in model.Parcalar)
            {
                var go = new GameObject(p.Ad); go.transform.SetParent(kok, false); go.transform.localPosition = p.Pivot;
                go.AddComponent<MeshFilter>().sharedMesh = p.Mesh;
                var r = go.AddComponent<MeshRenderer>(); bool on = p.Ad == "lamp_head", arka = p.Ad == "lamp_tail";
                r.sharedMaterial = on ? _mOn : arka ? _mArka : _mGovde; r.shadowCastingMode = on || arka ? ShadowCastingMode.Off : ShadowCastingMode.On;
                r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
            }
        }

        /// <summary>Arka lambanın parlaklığı (0..1).</summary>
        public void FrenIsigi(float fren)
        {
            _fren = fren; if (Mathf.Approximately(_fren, _uygulanan)) return; _uygulanan = _fren;
            _mArka.SetVector("_Renk", new Vector4(.44f + 1.8f * _fren, .004f, .004f + .11f * _fren, 0f));
            if (_mHale != null) _mHale.SetFloat("_Fren", _fren);
            if (_mYolArka != null) _mYolArka.SetFloat("_Carp", Mathf.Pow(_fren * (.42f + .34f * _far), 2.2f));
        }

        Material Mal(string golge, System.Action<Material> ayar)
        {
            var m = new Material(DunyaIsigi.Golge(golge)) { hideFlags = HideFlags.DontSave, name = golge };
            ayar(m); _uretilen.Add(m); return m;
        }

        // her lambanın üstüne bir hale, hepsi tek mesh; aynı yanda çok lamba varsa haleler küçülür
        void HaleKur(Transform skin, DunyaModel model, Vector4 hc)
        {
            var v = new List<DunyaKose>(); var ix = new List<int>();
            foreach (var p in model.Parcalar)
            {
                bool on = p.Ad == "lamp_head"; if (!on && p.Ad != "lamp_tail") continue;
                int say = p.Lambalar.Count; foreach (var b in p.Lambalar)
                {
                    var o = b.center + p.Pivot; o.z += on ? .16f : -.20f; float g = Mathf.Clamp(b.size.x, .14f, .62f) * (say > 4 ? .75f : 1f); int i = v.Count;
                    for (int k = 0; k < 4; k++) v.Add(new DunyaKose { Konum = o, Nx = (sbyte)((k & 1) == 0 ? -127 : 127), Ny = (sbyte)((k & 2) == 0 ? -127 : 127), Nz = (sbyte)(on ? 127 : -127), Renk = new Color32(255, 255, 255, (byte)(g * 255f)) });
                    ix.AddRange(new[] { i, i + 1, i + 2, i + 2, i + 1, i + 3 });
                }
            }
            if (v.Count == 0) return;
            var m = DunyaKose.Kur("Hale", v.ToArray(), v.Count, ix.ToArray(), ix.Count, false); m.bounds = new Bounds(Vector3.zero, Vector3.one * 12f); _uretilen.Add(m);
            _mHale = Mal("DunyaHale", q => { q.SetVector("_On", hc / 3f); q.SetFloat("_Far", _far); });
            var go = new GameObject("Hale"); go.layer = skin.gameObject.layer; go.transform.SetParent(skin, false);
            go.AddComponent<MeshFilter>().sharedMesh = m; Sade(go.AddComponent<MeshRenderer>(), _mHale);
        }

        static void Sade(MeshRenderer r, Material m) { r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; }

        // yola düşen far huzmesi ve fren kızıllığı
        void YolIsigiKur(DunyaArabaBilgi b)
        {
            _yol = new GameObject("YolIsigi").transform; _yol.SetParent(transform, false);
            System.Action<Material> ek = m => { m.EnableKeyword("_TOPLAMALI"); m.SetFloat("_Kay2", (float)BlendMode.One); m.SetFloat("_Hed", (float)BlendMode.One); m.SetFloat("_Yaz", 0f); m.SetFloat("_Kay", -6f); m.renderQueue = (int)RenderQueue.Transparent; };
            _mYolOn = Mal("DunyaParlak", ek); _mYolArka = Mal("DunyaParlak", ek);
            _rYolOn = Yama(true, b.SariFar ? new Color(.95f, .76f, .50f) : new Color(.73f, .84f, 1f), _mYolOn);
            _rYolArka = Yama(false, new Color(1f, .05f, .03f), _mYolArka);
            _mYolOn.SetFloat("_Carp", Mathf.Pow(.30f * _far, 2.2f));
        }

        Renderer Yama(bool on, Color c, Material mat)
        {
            int nx = 8, nz = on ? 16 : 10; var v = new DunyaKose[(nx + 1) * (nz + 1)]; var ix = new int[nx * nz * 6]; int q = 0;
            float Ss(float a, float b, float x) { x = Mathf.Clamp01((x - a) / (b - a)); return x * x * (3f - 2f * x); }
            for (int j = 0; j <= nz; j++) for (int i = 0; i <= nx; i++)
            {
                float x = i / (float)nx * 2f - 1f, z = j / (float)nz;
                float k = on ? Ss(0f, .16f, z) * Mathf.Pow(1f - z, 1.35f) * (Mathf.Exp(-(x - .36f) * (x - .36f) * 5f) + Mathf.Exp(-(x + .36f) * (x + .36f) * 5f)) : Ss(0f, .3f, z) * 1.25f * Mathf.Pow(1f - z, 1.4f) * Mathf.Exp(-x * x * 3.2f);
                k *= 1f - Ss(.72f, 1f, Mathf.Abs(x));
                v[j * (nx + 1) + i] = new DunyaKose { Konum = new Vector3(x * (on ? 1.15f + z * 3.6f : 1.15f + z * .5f), 0f, on ? 2.5f + z * YolYama : -2.1f - z * 3.4f), Ny = 127, Golge = 127, Renk = new Color(c.r * k, c.g * k, c.b * k, 1f) };   // stüdyoda ışık ekran renginde toplanıyordu: sönüm üssü onunla aynı
            }
            for (int j = 0; j < nz; j++) for (int i = 0; i < nx; i++) { int a = j * (nx + 1) + i; ix[q++] = a; ix[q++] = a + nx + 1; ix[q++] = a + 1; ix[q++] = a + 1; ix[q++] = a + nx + 1; ix[q++] = a + nx + 2; }
            var m = DunyaKose.Kur("YolIsigi", v, v.Length, ix, ix.Length, false); _uretilen.Add(m);
            var go = new GameObject(on ? "Far" : "Fren"); go.transform.SetParent(_yol, false); go.AddComponent<MeshFilter>().sharedMesh = m;
            var r = go.AddComponent<MeshRenderer>(); Sade(r, mat); return r;
        }

        readonly TrailRenderer[] _iz = new TrailRenderer[2]; Material _mIz; float _bosal;

        // arka lambaların ışık izi: frende kızıl, biriken enerji boşalırken altın
        void IzKur(Transform skin, DunyaModel model)
        {
            Vector3 sol = Vector3.zero, sag = Vector3.zero; bool var = false;
            foreach (var p in model.Parcalar) if (p.Ad == "lamp_tail" && p.Lambalar != null) foreach (var b in p.Lambalar)
            {
                var o = b.center + p.Pivot; o.z -= .08f; if (o.y > 1.25f) continue;
                if (!var || o.x < sol.x) sol = o; if (!var || o.x > sag.x) sag = o; var = true;
            }
            if (!var || sag.x - sol.x < .5f) return;
            _mIz = Mal("DunyaParlak", m => { m.EnableKeyword("_TOPLAMALI"); m.EnableKeyword("_KENAR"); m.SetFloat("_Kay2", (float)BlendMode.One); m.SetFloat("_Hed", (float)BlendMode.One); m.SetFloat("_Yaz", 0f); m.renderQueue = (int)RenderQueue.Transparent + 5; });
            for (int i = 0; i < 2; i++)
            {
                var go = new GameObject("LambaIzi"); go.transform.SetParent(skin, false); go.transform.localPosition = i == 0 ? sol : sag;
                var t = _iz[i] = go.AddComponent<TrailRenderer>(); t.sharedMaterial = _mIz; t.shadowCastingMode = ShadowCastingMode.Off; t.receiveShadows = false; t.lightProbeUsage = LightProbeUsage.Off;
                t.time = .17f; t.minVertexDistance = .3f; t.widthCurve = new AnimationCurve(new Keyframe(0f, .24f), new Keyframe(1f, .05f)); t.numCapVertices = 0; t.alignment = LineAlignment.View; t.emitting = false;
            }
        }

        void IzSur(float dt)
        {
            if (_iz[0] == null || _motor == null || _motor.Body == null) return;
            bool bosal = _motor.Releasing; _bosal = Mathf.MoveTowards(_bosal, bosal ? _motor.ReleaseStrength : 0f, dt * (bosal ? 12f : 4f));
            float hiz = Mathf.Clamp01(_motor.Body.linearVelocity.magnitude / 24f), k = Mathf.Max(_fren * .55f, _bosal) * hiz; bool ac = k > .04f && (_yarisci == null || !_yarisci.IsOut);
            var c = Color.Lerp(new Color(1f, .07f, .04f), new Color(1f, .62f, .12f), _bosal) * k; c.a = 1f; var son = new Color(0f, 0f, 0f, 1f);
            foreach (var t in _iz) { if (t.emitting != ac) { if (ac) t.Clear(); t.emitting = ac; } if (ac) { t.startColor = c; t.endColor = son; } }
        }

        void LateUpdate()
        {
            if (_motor == null || _mArka == null) return;
            float dt = Time.deltaTime; bool bas = _motor.Brake && _motor.EngineOn;
            FrenIsigi(Mathf.MoveTowards(_fren, bas ? 1f : 0f, dt * (bas ? 14f : 6f)));
            IzSur(dt);
            bool yerde = _tel == null || !_tel.IsAirborne;
            _rYolOn.enabled = yerde; _rYolArka.enabled = yerde && _fren > .02f;
            var e = transform.eulerAngles; float yunus = Mathf.DeltaAngle(0f, e.x); if (Mathf.Abs(yunus) < 4.5f) yunus = 0f;
            _yol.SetPositionAndRotation(transform.position + Vector3.up * .05f, Quaternion.Euler(yunus, e.y, 0f));

            // yolun dışında görünen zemin fizik zemininden yüksektir
            if (_salinim != null && _sahne != null && _yarisci != null)
            {
                float hw = _sahne.Zemin.At(_yarisci.Distance).Hw, d = Mathf.Abs(_yarisci.Lateral) - hw - 1.2f, h = d > 0f ? Mathf.Clamp01(d / 1.5f) * .45f : 0f;
                _kalk = Mathf.MoveTowards(_kalk, h, (dt > 0f ? dt : 1f) * 3f); _salinim.Lift = _kalk; if (_teker4 != null) _teker4.Lift = _kalk;
            }
        }

        void Temizle()
        {
            if (_yol != null) DunyaPaketi.Yok(_yol.gameObject);
            foreach (var o in _uretilen) DunyaPaketi.Yok(o);
            _uretilen.Clear(); _mHale = null; _mArka = null; _mYolArka = null; _mIz = null; _iz[0] = _iz[1] = null; _teker.Clear();
        }

        void OnDestroy() => Temizle();
    }
}
