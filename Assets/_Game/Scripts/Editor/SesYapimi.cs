using System.Linq;
using UnityEditor;
using UnityEngine;
using ApexBrake.Racing;

namespace ApexBrake.Editor
{
    /// <summary>Ses bankasını Assets/_Game/Audio'daki kayıtlardan doldurur (kaynak: ArtSource/audio/build_audio.py).</summary>
    public static class SesYapimi
    {
        const string Kok = "Assets/_Game/Audio/", Yol = "Assets/_Game/Resources/Ses/SesBankasi.asset";
        static readonly string[] Motorlar = { "v8_truck", "v8_muscle", "baja", "boxer", "turbo4", "diesel", "flat_high", "electric" };
        static readonly string[] Dunyalar = Dunya.DunyaPaketi.Anahtarlar;
        static readonly string[] Zeminler = { "asphalt", "asphalt", "snow", "sand", "gravel", "asphalt", "asphalt", "asphalt", "ash", "asphalt", "gravel", "asphalt", "wet", "gravel", "gravel", "asphalt", "ash" };
        static readonly string[] Gevsek = { "snow", "sand", "gravel", "ash" };

        static AudioClip Al(string ad)
        {
            foreach (var u in new[] { ".wav", ".ogg" }) { var c = AssetDatabase.LoadAssetAtPath<AudioClip>(Kok + ad + u); if (c != null) return c; }
            Debug.LogError("[SesYapimi] ses yok: " + ad); return null;
        }

        [MenuItem("Apex Brake/Ses bankasını üret")]
        public static void Uret()
        {
            if (!AssetDatabase.IsValidFolder("Assets/_Game/Resources/Ses")) AssetDatabase.CreateFolder("Assets/_Game/Resources", "Ses");
            var b = AssetDatabase.LoadAssetAtPath<SesBankasi>(Yol);
            if (b == null) { b = ScriptableObject.CreateInstance<SesBankasi>(); AssetDatabase.CreateAsset(b, Yol); }
            b.motorlar = Motorlar.Select(m => new SesBankasi.Motor { ad = m, gaz = Al("Engines/engine_" + m + "_on"), bos = Al("Engines/engine_" + m + "_off") }).ToArray();
            b.ortam = Dunyalar.Select(d => Al("Ambience/amb_" + d)).ToArray();
            b.zemin = Zeminler.Select(z => Al("Surface/surface_" + z)).ToArray();
            b.kayma = Zeminler.Select(z => Al("Surface/skid_" + (Gevsek.Contains(z) ? "loose" : "asphalt"))).ToArray();
            string[] kademe = { "1a", "1b", "2a", "2b", "3a", "3b" };
            b.carpma = kademe.Select(k => Al("Impacts/impact_" + k)).ToArray(); b.inis = kademe.Select(k => Al("Impacts/land_" + k)).ToArray();
            b.patlak = new[] { "a", "b", "c" }.Select(k => Al("Vehicle/pop_" + k)).ToArray();
            b.surtunme = Al("Impacts/scrape"); b.ruzgar = Al("Surface/wind"); b.vites = Al("Vehicle/gear"); b.turbo = Al("Vehicle/turbo");
            b.tik = Al("Ui/ui_click"); b.hata = Al("Ui/ui_error"); b.satinal = Al("Ui/ui_buy"); b.yukselt = Al("Ui/ui_upgrade"); b.acilis = Al("Ui/ui_unlock");
            b.geriSayim = Al("Ui/countdown"); b.basla = Al("Ui/go"); b.kazandin = Al("Ui/finish_win"); b.kaybettin = Al("Ui/finish_lose");
            EditorUtility.SetDirty(b); AssetDatabase.SaveAssets();
        }
    }

    /// <summary>Ses içe aktarma: kısa ve döngülü sesler açık bellekte ADPCM, uzun ortam sesleri sıkışık; hiçbiri baştan yüklenmez (arayüz sesleri hariç).</summary>
    public sealed class SesIceAktar : AssetPostprocessor
    {
        const string Kok = "Assets/_Game/Audio/";
        public override uint GetVersion() => 1;

        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith(Kok)) return;
            var a = (AudioImporter)assetImporter; string k = assetPath.Substring(Kok.Length); bool uzun = k.StartsWith("Ambience/"), motor = k.StartsWith("Engines/");
            a.forceToMono = true; a.loadInBackground = uzun;
            var s = a.defaultSampleSettings;
            s.loadType = uzun ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad;
            s.compressionFormat = uzun ? AudioCompressionFormat.Vorbis : motor ? AudioCompressionFormat.PCM : AudioCompressionFormat.ADPCM; s.quality = .6f;   // motor döngüsü dikişsiz kalsın
            s.preloadAudioData = k.StartsWith("Ui/"); a.defaultSampleSettings = s;
        }
    }
}
