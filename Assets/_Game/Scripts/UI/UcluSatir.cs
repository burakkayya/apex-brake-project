using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>Yan yana üç simge ve altlarında kısa yazıları: bölümün hedefleri ya da günün pistinin madalyaları. Alınanlar renkli, öbürleri soluktur.</summary>
    public sealed class UcluSatir : MonoBehaviour
    {
        public static readonly Color Altin = new Color(1f, .80f, .22f), Gumus = new Color(.93f, .96f, 1f), Bronz = new Color(.93f, .60f, .36f);
        readonly RawImage[] _s = new RawImage[3]; readonly TMP_Text[] _y = new TMP_Text[3]; Color _acik, _soluk;
        public RectTransform Rt => (RectTransform)transform;
        public Transform Simge(int i) => _s[i].transform;

        public static UcluSatir Kur(Transform p, Vector2 capa, Vector2 yer, Vector2 boy, float simge, float punto, Color yazi, Color soluk)
        {
            var rt = U.Rect("Uclu", p, capa, yer, boy); var u = rt.gameObject.AddComponent<UcluSatir>(); u._acik = yazi; u._soluk = soluk; float en = boy.x / 3f, alt = boy.y - simge - 8f;
            for (int i = 0; i < 3; i++)
            {
                u._s[i] = Stil.Simge("star_bos", rt, U.Top, new Vector2((i - 1) * en, -simge * .5f), simge);
                var t = u._y[i] = Stil.Yazi("Yazi", rt, U.Bottom, new Vector2((i - 1) * en, alt * .5f), new Vector2(en - 24f, alt), punto, yazi, Theme.Font.Bold); t.textWrappingMode = TextWrappingModes.Normal; t.lineSpacing = -18f;
            }
            return u;
        }

        void Yaz(int i, string simge, Color renk, string yazi, bool alindi) { Stil.Degistir(_s[i], simge); _s[i].color = renk; _y[i].text = yazi; _y[i].color = alindi ? _acik : _soluk; }

        public void Hedefler(LevelGoals g, int bitler)
        {
            string[] y = { LanguageService.Get("goal_win"), GoalText.Time(g), GoalText.Task(g) };
            for (int i = 0; i < 3; i++) { bool a = (bitler >> i & 1) != 0; Yaz(i, a ? "star" : "star_bos", Color.white, y[i], a); }
        }

        /// <summary>Soldan sağa bronz, gümüş, altın ve gereken süreler.</summary>
        public void Madalyalar(DailyTrack g, int madalya)
        {
            for (int i = 0; i < 3; i++)
            {
                bool a = madalya > i; var c = MadalyaRengi(i + 1); string sure = i == 0 ? LanguageService.Get("st_finish_it") : LanguageService.Format("res_time", GoalText.Seconds(i == 1 ? g.Silver : g.Gold));
                Yaz(i, "medal", a ? c : Color.Lerp(c, new Color(.45f, .5f, .62f), .75f).WithA(.8f), LanguageService.Get("medal_" + (i + 1)) + "\n" + sure, a);
            }
        }
        public static Color MadalyaRengi(int m) => m == 3 ? Altin : m == 2 ? Gumus : Bronz;
    }
}
