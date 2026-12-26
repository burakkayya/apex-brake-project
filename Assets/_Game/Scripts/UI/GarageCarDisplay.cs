using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using ApexBrake.Dunya;
using ApexBrake.Game;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Garaj: arkada dünyanın kendi manzarası (önceden çekilmiş resim), önünde seçilen gerçek 3B araba (başka dünyanın arabası da olabilir). Işık ve kamera resmin
    /// çekildiği yerle aynıdır (<see cref="GarajPozu"/>), bu yüzden araba manzaraya oturur; gölgesi zemine düşer.
    /// </summary>
    public sealed class GarageCarDisplay : MonoBehaviour
    {
        public Light gunes;
        public Camera kamera;

        DunyaPaketi _paket, _misafir; DunyaIsigi _isik; DunyaAraba _araba; Transform _sahne; Material _tutar; Mesh _zemin;
        int _dunya, _no = -1; float _gir = 1f, _dolu;
        UiFoto _fon;

        public int Dunya => _dunya;
        public int ArabaNo => _no;

        /// <summary>Dünyanın manzarasını ve verilen arabayı (Cars kimliği) gösterir.</summary>
        public void Goster(int dunya, int no)
        {
            bool yeniDunya = dunya != _dunya;
            if (!yeniDunya && no == _no) return;
            if (yeniDunya) DunyaKur(dunya);
            _no = no; if (_paket == null) return;
            if (_araba != null) DunyaPaketi.Yok(_araba.gameObject);
            int ev = Cars.World(no); var p = _paket;
            if (ev != dunya)
            {
                if (_misafir == null || _misafir.Anahtar != DunyaPaketi.Anahtarlar[ev - 1]) { _misafir?.Dispose(); _misafir = DunyaPaketi.Yukle(ev); }
                if (_misafir != null) p = _misafir;
            }
            _araba = DunyaAraba.Vitrin(_sahne, p, Cars.Slot(no), _bolum.Far); _gir = 0f; Yerlestir();
        }

        DunyaBolum _bolum;
        void DunyaKur(int dunya)
        {
            _dunya = dunya; _isik?.Dispose(); _isik = null; _paket?.Dispose(); _paket = DunyaPaketi.Yukle(dunya);
            string ad = DunyaPaketi.Anahtarlar[dunya - 1]; if (_fon == null) FonKur(); Stil.Resim(_fon, "UI/Dunya/" + ad + "_garaj");
            if (_paket == null) return;
            var z = GarajPozu.Oku(ad); _bolum = _paket.Bolum(z.Bolum); _bolum.SisYogunlugu = 0f; _bolum.Islak = false;
            _isik = new DunyaIsigi(_bolum, _bolum.Hamlar.Length > 0, 1024);
            if (_sahne == null) { _sahne = new GameObject("Vitrin").transform; _sahne.SetParent(transform, false); ZeminKur(); }
            _sahne.rotation = Quaternion.Euler(0f, z.Yon, 0f);
            if (gunes != null) gunes.transform.rotation = Quaternion.LookRotation(-_bolum.Gunes);
            var s = _bolum.GunesRengi * _bolum.GunesSiddeti * Mathf.Max(.05f, _bolum.Gunes.y); var g = (_bolum.IsikTepe * .7f + _bolum.IsikUfuk * .3f) * (2.4f * _bolum.GokSiddeti);
            _tutar.SetVector("_Golge", new Vector4(g.x / (g.x + s.x), g.y / (g.y + s.y), g.z / (g.z + s.z), 1f));
            RenderSettings.fog = false; RenderSettings.skybox = null; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.gray;
        }

        void FonKur()
        {
            var c = U.BackdropCanvas("GarajFonu", kamera, 60f); c.sortingOrder = -10; c.transform.SetParent(transform, false); _fon = Stil.Foto("Manzara", c.transform, null);
        }

        void ZeminKur()
        {
            _tutar = new Material(DunyaIsigi.Golge("DunyaGolgeTutar")) { hideFlags = HideFlags.DontSave }; const float n = 12f;
            _zemin = new Mesh { name = "GolgeZemini", hideFlags = HideFlags.DontSave, vertices = new[] { new Vector3(-n, 0, -n), new Vector3(n, 0, -n), new Vector3(-n, 0, n), new Vector3(n, 0, n) }, normals = new[] { Vector3.up, Vector3.up, Vector3.up, Vector3.up }, triangles = new[] { 0, 2, 1, 1, 2, 3 } };
            var go = new GameObject("GolgeZemini"); go.transform.SetParent(_sahne, false); go.AddComponent<MeshFilter>().sharedMesh = _zemin; var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = _tutar; r.shadowCastingMode = ShadowCastingMode.Off;
        }

        void Update() { if (_sahne != null) { GarajPozu.Kamera(kamera, _sahne.position, _sahne.rotation); _fon.transform.localScale = Vector3.one * GarajPozu.Buyume(kamera.aspect); } if (_gir < 1f) { _gir = Mathf.Min(1f, _gir + Zaman.Dt / .75f); _dolu = .55f * _gir; Yerlestir(); } }

        // araba geriden süzülüp durur: burnu dalar, kanadı kalkar, frenin enerjisi arka ışık yayına dolar
        void Yerlestir()
        {
            if (_araba == null) return; float k = 1f - Mathf.Pow(1f - _gir, 3f), yol = Mathf.Lerp(-9f, 0f, k), dal = Mathf.Sin(Mathf.Clamp01((_gir - .55f) / .45f) * Mathf.PI) * 1.4f;
            _araba.transform.localPosition = new Vector3(0f, 0f, yol); _araba.transform.localRotation = Quaternion.Euler(dal, 0f, 0f); _araba.TekerDondur(yol); _araba.Goster(_gir > .35f ? Mathf.Clamp01((1f - _gir) * 5f) : 0f, _dolu);
        }

        void OnDestroy() { _isik?.Dispose(); _paket?.Dispose(); _misafir?.Dispose(); DunyaPaketi.Yok(_tutar); DunyaPaketi.Yok(_zemin); }
    }
}
