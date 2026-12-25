using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using UnityEngine;
using ApexBrake.Game;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Bir yarışın izi: yolun her 4 metresinde oyuncunun yanal yeri ve süresi. En iyi yarışınki bölüm başına küçük bir metin dosyasında durur ve
    /// sonraki denemede önünde giden ışık olarak görünür.
    /// </summary>
    public sealed class IzKaydi
    {
        public const float Adim = 4f;
        /// <summary>Oyun oturumu bağlar; boşsa iz ne okunur ne yazılır.</summary>
        public static ISaveStorage Depo;

        readonly List<float> _yan = new List<float>(), _sure = new List<float>();
        public int Sayi => _yan.Count;
        public float BitisSuresi { get; private set; }

        public void Basla() { _yan.Clear(); _sure.Clear(); BitisSuresi = 0f; }

        public void Ekle(float mesafe, float yan, float sure)
        {
            while (_yan.Count * Adim <= mesafe) { _yan.Add(yan); _sure.Add(sure); }
        }

        /// <summary>Verilen sürede izin yoldaki yeri (m) ve yanı; iz bittiyse false.</summary>
        public bool Yer(float sure, out float mesafe, out float yan)
        {
            mesafe = yan = 0f; int n = _sure.Count; if (n < 2 || sure < 0f || sure > _sure[n - 1]) return false;
            int a = 0, b = n - 1; while (b - a > 1) { int o = (a + b) / 2; if (_sure[o] <= sure) a = o; else b = o; }
            float k = Mathf.Clamp01((sure - _sure[a]) / Mathf.Max(1e-4f, _sure[b] - _sure[a])); mesafe = (a + k) * Adim; yan = Mathf.Lerp(_yan[a], _yan[b], k); return true;
        }

        public float YanAt(float mesafe)
        {
            if (_yan.Count == 0) return 0f; float x = Mathf.Clamp(mesafe / Adim, 0f, _yan.Count - 1); int a = (int)x; return Mathf.Lerp(_yan[a], _yan[Mathf.Min(a + 1, _yan.Count - 1)], x - a);
        }

        static string Ad(int dunya, int bolum) => $"iz_{dunya}_{bolum}.txt";

        public static IzKaydi Oku(int dunya, int bolum)
        {
            try { return Depo != null && Depo.Exists(Ad(dunya, bolum)) ? Coz(Depo.Read(Ad(dunya, bolum))) : null; }
            catch (Exception e) { Debug.LogWarning("[Iz] okunamadı: " + e.Message); return null; }
        }

        /// <summary>Kayıtlı izden hızlıysa yerine yazar.</summary>
        public bool Kaydet(int dunya, int bolum, float bitis)
        {
            if (Depo == null || _yan.Count < 10) return false; var eski = Oku(dunya, bolum); if (eski != null && eski.BitisSuresi <= bitis) return false;
            BitisSuresi = bitis;
            try { Depo.Write("iz.tmp", Yaz()); Depo.Replace("iz.tmp", Ad(dunya, bolum)); return true; }
            catch (Exception e) { Debug.LogWarning("[Iz] yazılamadı: " + e.Message); return false; }
        }

        /// <summary>1;bitiş ms;yanlar cm;süre adımları ms (virgülle).</summary>
        public string Yaz()
        {
            var c = CultureInfo.InvariantCulture; var b = new StringBuilder("1;").Append(Mathf.RoundToInt(BitisSuresi * 1000f).ToString(c)).Append(';'); int once = 0;
            for (int i = 0; i < _yan.Count; i++) { if (i > 0) b.Append(','); b.Append(Mathf.RoundToInt(_yan[i] * 100f).ToString(c)); }
            b.Append(';');
            for (int i = 0; i < _sure.Count; i++) { int ms = Mathf.RoundToInt(_sure[i] * 1000f); if (i > 0) b.Append(','); b.Append((ms - once).ToString(c)); once = ms; }
            return b.ToString();
        }

        /// <summary>Bozuk metinde null.</summary>
        public static IzKaydi Coz(string s)
        {
            var c = CultureInfo.InvariantCulture; var p = (s ?? "").Trim().Split(';'); if (p.Length != 4 || p[0] != "1" || !int.TryParse(p[1], NumberStyles.Integer, c, out int bitis) || bitis <= 0) return null;
            var y = p[2].Split(','); var t = p[3].Split(','); if (y.Length != t.Length || y.Length < 2 || y.Length > 4000) return null;
            var iz = new IzKaydi { BitisSuresi = bitis / 1000f }; int ms = 0;
            for (int i = 0; i < y.Length; i++)
            {
                if (!int.TryParse(y[i], NumberStyles.Integer, c, out int cm) || !int.TryParse(t[i], NumberStyles.Integer, c, out int d) || d < 0 || Math.Abs(cm) > 3000) return null;
                ms += d; iz._yan.Add(cm / 100f); iz._sure.Add(ms / 1000f);
            }
            return iz;
        }
    }
}
