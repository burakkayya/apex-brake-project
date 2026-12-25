using UnityEditor;
using UnityEngine;

namespace ApexBrake.Editor
{
    /// <summary>Menü resimlerinin içe aktarma ayarı: mip yok, kenar tekrar etmez, telefonda ASTC; simge atlası keskin kalsın diye 4×4.</summary>
    public sealed class ArayuzDoku : AssetPostprocessor
    {
        const string Kok = "Assets/_Game/Resources/UI/";
        public override uint GetVersion() => 1;

        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Kok) || assetPath.StartsWith(Kok + "Fonts/")) return;
            var t = (TextureImporter)assetImporter; bool simge = assetPath.EndsWith(".png");
            t.textureType = TextureImporterType.Default; t.mipmapEnabled = false; t.npotScale = TextureImporterNPOTScale.None; t.wrapMode = TextureWrapMode.Clamp; t.filterMode = FilterMode.Bilinear;
            t.alphaIsTransparency = simge; t.isReadable = false; t.maxTextureSize = 2048; t.textureCompression = TextureImporterCompression.CompressedHQ;
            foreach (var p in new[] { "Android", "iPhone" })
                t.SetPlatformTextureSettings(new TextureImporterPlatformSettings { name = p, overridden = true, maxTextureSize = 2048, format = simge ? TextureImporterFormat.ASTC_4x4 : TextureImporterFormat.ASTC_6x6 });
        }
    }
}
