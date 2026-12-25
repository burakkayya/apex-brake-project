using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>Yükseltme kartı: açık panel; simge, ad, seviye ve altta fiyat şeridi (para yetiyorsa sarı). Alınca zıplar, "+1" yükselir.</summary>
    public sealed class UpgradeCard : MonoBehaviour
    {
        public UpgradeKind kind;
        public Button button;
        public UiKalip govde, serit;
        public RawImage simge, para;
        public TMP_Text nameText, levelText, priceText;
        public MainScreen owner;

        static readonly string[] Keys = { "upg_accel", "upg_speed", "upg_tire", "upg_energy" };
        static readonly string[] Simgeler = { "accel", "speed", "tire", "energy" };
        static readonly Color[] Renkler = { Theme.Hex(0xFFC928), Theme.Hex(0x4BA6F5), Color.white, Theme.Hex(0x3CCB8B) };

        public Color Accent => Renkler[(int)kind];
        public bool Interactable => button != null && button.interactable;
        public Vector3 IconWorld => simge != null ? simge.transform.position : transform.position;

        public static UpgradeCard Create(RectTransform wrap, UpgradeKind k, MainScreen owner)
        {
            var rt = U.Stretch("Card", wrap); var c = rt.gameObject.AddComponent<UpgradeCard>(); c.kind = k; c.owner = owner; int i = (int)k; float en = wrap.sizeDelta.x;
            c.govde = Stil.Kalip(rt, Ton.Panel, 22f, 14f, 13f, true);
            c.button = rt.gameObject.AddComponent<Button>(); c.button.targetGraphic = c.govde; c.button.transition = Selectable.Transition.None; rt.gameObject.AddComponent<PressFx>().pressed = .96f;
            c.simge = Stil.Simge(Simgeler[i], rt, U.Top, new Vector2(0f, -78f), 96f); c.simge.gameObject.AddComponent<Floaty>().amp = 6f; c.simge.GetComponent<Floaty>().phase = i * 1.3f;
            c.nameText = Stil.Yazi("Name", rt, U.Top, new Vector2(0f, -156f), new Vector2(en - 20f, 52f), 43f, Stil.Murekkep, Theme.Font.Heavy);
            c.levelText = Stil.Yazi("Level", rt, U.Top, new Vector2(0f, -205f), new Vector2(en - 20f, 44f), 36f, Stil.Gri, Theme.Font.Body);
            var s = U.Rect("Fiyat", rt, U.Bottom, U.Bottom, new Vector2(0f, 14f), new Vector2(en, 92f)); c.serit = Stil.Kalip(s, Ton.Sari, 20f, 0f, 9f);
            c.para = Stil.Simge("coin", s, U.Center, new Vector2(-64f, 0f), 42f); c.priceText = Stil.Yazi("Deger", s, U.Center, new Vector2(26f, 1f), new Vector2(136f, 70f), 42f, Stil.Murekkep, Theme.Font.Heavy);
            c.button.onClick.AddListener(c.OnTap); return c;
        }

        void OnTap()
        {
            var s = GameSession.Instance; if (s == null || !s.TryBuy(kind)) return;
            ApexBrake.Racing.UiSound.Play(ApexBrake.Racing.SfxSynth.Upgrade(), 0.8f); ApexBrake.Racing.Haptics.Pulse(0.5f);
            Tw.Kill(transform, "pop"); Tw.Scale(transform, 1.06f, 1f, .35f, Ease.OutBack).SetTag("pop"); Tw.Kill(simge.transform); Tw.Scale(simge.transform, 1.35f, 1f, .4f, Ease.OutBack);
            var t = U.Text("Plus", transform, U.Top, new Vector2(0f, 10f), new Vector2(160f, 80f), 62f, Theme.Font.Title); Stil.Sert(t); t.color = Stil.Sari; t.text = "+1";
            var rt = (RectTransform)t.transform; Tw.Move(rt, rt.anchoredPosition, rt.anchoredPosition + new Vector2(0f, 90f), .7f, Ease.OutCubic);
            Tw.Fade(U.Group(t.gameObject), 1f, 0f, .3f, Ease.InQuad, .4f).OnComplete(() => { if (t != null) Destroy(t.gameObject); });
            if (owner != null) owner.Celebrate(this);
        }

        public void Refresh()
        {
            var s = GameSession.Instance; if (s == null) return;
            bool dolu = Progression.IsMaxed(s.State, kind), can = Progression.CanBuy(s.State, s.Balance, kind);
            nameText.text = LanguageService.Get(Keys[(int)kind]); levelText.text = LanguageService.Format("upg_level", s.State.Level(kind), BalanceTable.MaxUpgradeLevel);
            priceText.text = dolu ? LanguageService.Get("upg_max") : MoneyFormat.Short(Progression.Cost(s.State, s.Balance, kind));
            para.gameObject.SetActive(!dolu); ((RectTransform)priceText.transform).anchoredPosition = new Vector2(dolu ? 0f : 26f, 1f);
            serit.Ton = can || dolu ? Ton.Sari : Ton.Pasif; priceText.color = can || dolu ? Stil.Murekkep : Stil.Gri; para.color = can ? Color.white : new Color(1f, 1f, 1f, .55f);
            simge.color = can || dolu ? Color.white : new Color(1f, 1f, 1f, .75f); button.interactable = can;
        }
    }
}
