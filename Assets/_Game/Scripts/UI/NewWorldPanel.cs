using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Dunya;
using ApexBrake.Localization;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>Yeni dünya açılınca: gök, dünyanın adı ve yukarıdan inen adası; PİSTE ÇIK ilk bölümü başlatır.</summary>
    public sealed class NewWorldPanel : MonoBehaviour
    {
        Sayfa _sayfa; System.Action _git; public bool IsOpen => _sayfa != null && _sayfa.Acik;

        public static NewWorldPanel Show(Transform parent, int dunya, System.Action git)
        {
            var s = Sayfa.Kur(parent, "NewWorldCanvas", 60); var p = s.gameObject.AddComponent<NewWorldPanel>(); p._sayfa = s; p._git = git; p.Build(dunya); s.Ac(0f); return p;
        }

        public void Go() { var g = _git; _git = null; g?.Invoke(); }

        void Build(int dunya)
        {
            Stil.Foto("Gok", _sayfa.Kok, "UI/gok"); var g = _sayfa.Guvenli;
            var k = Stil.Sert(Stil.Yazi("Ust", g, U.Top, new Vector2(0f, -122f), new Vector2(980f, 80f), 66f, Color.white, Theme.Font.Title)); k.text = LanguageService.Get("new_world");
            var ad = Stil.Sert(Stil.Yazi("Ad", g, U.Top, new Vector2(0f, -250f), new Vector2(1000f, 180f), 172f, Color.white, Theme.Font.Title), .7f); ad.text = LanguageService.Upper(WorldNames.World(dunya));
            var ag = U.Group(ad.gameObject); Tw.Fade(ag, 0f, 1f, .12f, Ease.OutQuad, .55f); Tw.Scale(ad.transform, 2.1f, 1f, .34f, Ease.OutCubic, .55f);

            var ada = U.Stretch("Ada", g); ada.offsetMin = new Vector2(0f, 690f); ada.offsetMax = new Vector2(0f, -350f); var i = U.Stretch("Resim", ada); var r = i.gameObject.AddComponent<RawImage>(); r.raycastTarget = false; r.texture = Resources.Load<Texture2D>("UI/Dunya/" + DunyaPaketi.Anahtarlar[dunya - 1] + "_ada");
            var f = i.gameObject.AddComponent<AspectRatioFitter>(); f.aspectMode = AspectRatioFitter.AspectMode.FitInParent; f.aspectRatio = 1f; var ig = U.Group(i.gameObject); Tw.Fade(ig, 0f, 1f, .15f, Ease.OutQuad, .15f); Tw.To(ada, .7f, x => { if (ada != null) ada.anchoredPosition = new Vector2(0f, 170f + 900f * (1f - x)); }, Ease.OutBounce, .15f);

            var p = U.Rect("Panel", g, U.Bottom, U.Bottom, new Vector2(0f, 330f), new Vector2(992f, 300f)); Stil.Panel(p); Satir(p, 58f, "flag", "new_content"); Satir(p, -52f, "speed", "new_reset"); U.PopIn(p, .8f, 1f, -110f);
            var w = U.Rect("Git", g, U.Bottom, new Vector2(0f, 60f + 105f), new Vector2(992f, 210f)); U.PopIn(w, .95f, 1f, -110f);
            var v = U.Stretch("Vurus", w); v.gameObject.AddComponent<Vurus>(); Stil.Dugme("Dugme", v, U.Center, Vector2.zero, new Vector2(992f, 210f), Ton.Sari, LanguageService.Get("new_go"), null, 84f, Go);
        }

        static void Satir(RectTransform p, float y, string simge, string yazi)
        {
            Stil.Simge(simge, p, U.Left, new Vector2(102f, y + 4f), 92f); Stil.Yazi("Yazi", p, U.Left, new Vector2(175f + 390f, y + 4f), new Vector2(780f, 80f), 50f, Stil.Murekkep, Theme.Font.Bold, TextAlignmentOptions.Left).text = LanguageService.Get(yazi);
        }
    }
}
