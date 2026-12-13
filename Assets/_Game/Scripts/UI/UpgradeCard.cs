using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Yükseltme kartı (arcade): renkli ikon dairesi, ad, seviye rozeti, fiyat hapı. Para yetiyorsa canlı, yeşil fiyatlı ve dokunulabilir;
    /// yetmiyorsa soluk ve fiyat kırmızı; tavanda MAKS. Satın alınca kart zıplar, parıltı saçar, "+1" yükselir.
    /// </summary>
    public sealed class UpgradeCard : MonoBehaviour
    {
        public UpgradeKind kind;
        public Button button;
        public UiShape background, iconDisk, pricePill;
        public TMP_Text nameText, levelText, priceText, iconText;
        public MainScreen owner;

        static readonly string[] Keys = { "upg_accel", "upg_speed", "upg_tire", "upg_income" };
        static readonly string[] Icons = { Theme.IcBolt, Theme.IcSpeed, Theme.IcTire, Theme.IcCoin };
        static readonly Color[] Accents = { Theme.Yellow, Theme.Cyan, Theme.Purple, Theme.Green };

        public Color Accent => Accents[(int)kind];
        public bool Interactable => button != null && button.interactable;
        int _shownLevel = -1;

        public static UpgradeCard Create(RectTransform wrap, UpgradeKind k, MainScreen owner)
        {
            var rt = U.Stretch("Card", wrap);
            var c = rt.gameObject.AddComponent<UpgradeCard>();
            c.kind = k; c.owner = owner;
            var acc = Accents[(int)k];
            c.background = U.Panel(rt, 30f, 14f, true);
            c.background.Gloss = 0.6f;
            c.button = rt.gameObject.AddComponent<Button>();
            c.button.targetGraphic = c.background;
            c.button.transition = Selectable.Transition.None;
            rt.gameObject.AddComponent<PressFx>();

            var disk = U.Rect("IconDisk", rt, U.Top, new Vector2(0f, -88f), new Vector2(124f, 124f));
            c.iconDisk = U.Shape(disk, Color.Lerp(acc, Color.white, 0.35f), acc * 0.75f, 62f);
            c.iconDisk.Outline = 4f; c.iconDisk.OutlineColor = new Color(1f, 1f, 1f, 0.5f);
            c.iconDisk.SetShadow(16f, new Vector2(0f, -6f), acc.WithA(0.45f));
            c.iconText = U.Icon("Icon", disk, U.Center, Vector2.zero, 74f, Icons[(int)k], Theme.Ink);

            c.nameText = U.Text("Name", rt, U.Top, new Vector2(0f, -192f), new Vector2(230f, 56f), 44f, Theme.Font.Heavy, Theme.Style.Shadow);
            c.nameText.enableAutoSizing = true; c.nameText.fontSizeMin = 26; c.nameText.fontSizeMax = 44;

            var lvl = U.Rect("LevelBadge", rt, U.Top, new Vector2(0f, -250f), new Vector2(130f, 50f));
            var lb = U.Shape(lvl, Theme.Hex(0x0B0F2E, 0.75f), Theme.Hex(0x0B0F2E, 0.6f), 25f);
            lb.Outline = 2f; lb.OutlineColor = acc.WithA(0.6f);
            c.levelText = U.Text("Level", lvl, U.Center, new Vector2(0f, 1f), new Vector2(124f, 48f), 34f, Theme.Font.Bold, Theme.Style.Plain, TextAlignmentOptions.Center, acc);

            var price = U.Rect("Price", rt, U.Bottom, new Vector2(0f, 58f), new Vector2(214f, 78f));
            c.pricePill = U.Shape(price, Theme.Green, Theme.GreenDark, 39f);
            c.pricePill.Outline = 3f; c.pricePill.OutlineColor = new Color(1f, 1f, 1f, 0.35f); c.pricePill.Gloss = 1f;
            U.Icon("Coin", price, U.Left, new Vector2(40f, 0f), 42f, Theme.IcCoin, Theme.Gold);
            c.priceText = U.Text("Value", price, U.Center, new Vector2(20f, 2f), new Vector2(150f, 70f), 44f, Theme.Font.Heavy, Theme.Style.Shadow);
            c.priceText.enableAutoSizing = true; c.priceText.fontSizeMin = 24; c.priceText.fontSizeMax = 44;

            c.button.onClick.AddListener(c.OnTap);
            return c;
        }

        void OnTap()
        {
            var s = GameSession.Instance;
            if (s != null && s.TryBuy(kind))
            {
                ApexBrake.Racing.UiSound.Play(ApexBrake.Racing.SfxSynth.Purchase(), 0.8f);
                ApexBrake.Racing.Haptics.Pulse(0.6f);
                Tw.Kill(transform, "pop");
                Tw.Scale(transform, 1.14f, 1f, 0.45f, Ease.OutElastic).SetTag("pop");
                Tw.Kill(iconDisk.transform);
                Tw.Rotate(iconDisk.transform, -25f, 0f, 0.5f, Ease.OutBack);
                FloatPlusOne();
                if (owner != null) owner.Celebrate(this);
            }
        }

        void FloatPlusOne()
        {
            var t = U.Text("Plus", transform, U.Top, new Vector2(0f, -150f), new Vector2(200f, 80f), 64f, Theme.Font.Title, Theme.Style.Outline, TextAlignmentOptions.Center, Accent);
            t.text = "+1";
            var rt = (RectTransform)t.transform;
            var g = U.Group(t.gameObject);
            Tw.Move(rt, rt.anchoredPosition, rt.anchoredPosition + new Vector2(0f, 150f), 0.8f, Ease.OutCubic);
            Tw.Fade(g, 1f, 0f, 0.35f, Ease.InQuad, 0.45f).OnComplete(() => { if (t != null) Destroy(t.gameObject); });
        }

        public void Refresh()
        {
            var s = GameSession.Instance;
            if (s == null) return;
            int lvl = s.State.Level(kind);
            bool maxed = Progression.IsMaxed(s.State, kind);
            bool can = Progression.CanBuy(s.State, s.Balance, kind);
            nameText.text = LanguageService.Get(Keys[(int)kind]);
            levelText.text = LanguageService.Format("upg_level", lvl);
            priceText.text = maxed ? LanguageService.Get("upg_max") : MoneyFormat.Short(Progression.Cost(s.State, s.Balance, kind));
            if (maxed) pricePill.SetGradient(Theme.Gold, Theme.Bronze);
            else if (can) pricePill.SetGradient(Theme.Hex(0x3CEB95), Theme.GreenDark);
            else pricePill.SetGradient(Theme.Hex(0x4A5280), Theme.Hex(0x2C3360));
            priceText.color = maxed || can ? Color.white : Theme.Hex(0xFF8A9B);
            button.interactable = can;
            var g = U.Group(gameObject);
            g.alpha = can || maxed ? 1f : 0.78f;
            iconDisk.color = can || maxed ? Color.white : new Color(0.7f, 0.7f, 0.8f, 1f);
            if (_shownLevel >= 0 && lvl > _shownLevel) { Tw.Kill(levelText.transform); Tw.Scale(levelText.transform, 1.5f, 1f, 0.4f, Ease.OutBack); }
            _shownLevel = lvl;
        }
    }
}
