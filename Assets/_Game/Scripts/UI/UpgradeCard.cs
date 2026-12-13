using System.Globalization;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Yükseltme kartı: solda tür renginde ikon kutusu; ortada ad, seviye ve toplam etki (ör. "+26%"); sağda fiyat kutusu.
    /// Para yetiyorsa fiyat kutusu sarı (ana eylem rengi) ve kart dokunulabilir; yetmiyorsa koyu ve soluk; tavanda MAKS.
    /// Satın alınca kart hafifçe zıplar, ikon kutusu parlar, seviye ve etki yenilenir, "+1" yükselir.
    /// </summary>
    public sealed class UpgradeCard : MonoBehaviour
    {
        public UpgradeKind kind;
        public Button button;
        public UiShape background, iconDisk, pricePill;
        public TMP_Text nameText, levelText, priceText, iconText, effectText, priceCaption, priceCoin;
        public MainScreen owner;

        static readonly string[] Keys = { "upg_accel", "upg_speed", "upg_tire", "upg_income" };
        static readonly string[] Icons = { Theme.IcBolt, Theme.IcSpeed, Theme.IcTire, Theme.IcCoin };
        static readonly Color[] Accents = { Theme.Accent, Theme.Cyan, Theme.Violet, Theme.Green };

        public Color Accent => Accents[(int)kind];
        public bool Interactable => button != null && button.interactable;
        public Vector3 IconWorld => iconDisk != null ? iconDisk.transform.position : transform.position;
        int _shownLevel = -1;

        public static UpgradeCard Create(RectTransform wrap, UpgradeKind k, MainScreen owner)
        {
            var rt = U.Stretch("Card", wrap);
            var c = rt.gameObject.AddComponent<UpgradeCard>();
            c.kind = k; c.owner = owner;
            var acc = Accents[(int)k];
            c.background = U.Card(rt, 18f, true);
            c.button = rt.gameObject.AddComponent<Button>();
            c.button.targetGraphic = c.background;
            c.button.transition = Selectable.Transition.None;
            rt.gameObject.AddComponent<PressFx>().pressed = 0.97f;

            // ikon kutusu
            var disk = U.Rect("IconBox", rt, U.Left, new Vector2(24f + 56f, 0f), new Vector2(112f, 112f));
            c.iconDisk = U.Shape(disk, acc.WithA(0.2f), acc.WithA(0.08f), 14f);
            c.iconDisk.Chamfer = true;
            c.iconDisk.SetOutline(2f, acc.WithA(0.55f), acc.WithA(0.18f));
            c.iconText = U.Icon("Icon", disk, U.Center, Vector2.zero, 60f, Icons[(int)k], acc);

            // metinler
            c.nameText = U.Text("Name", rt, U.Left, new Vector2(241f, 40f), new Vector2(170f, 52f), 42f, Theme.Font.Heavy, Theme.Style.Plain, TextAlignmentOptions.Left);
            c.nameText.enableAutoSizing = true; c.nameText.fontSizeMin = 28; c.nameText.fontSizeMax = 42;
            c.levelText = U.Caption("Level", rt, U.Left, new Vector2(241f, -6f), new Vector2(170f, 34f), "", 24f, TextAlignmentOptions.Left, Theme.Text2, 5f);
            c.effectText = U.Text("Effect", rt, U.Left, new Vector2(241f, -46f), new Vector2(170f, 40f), 32f, Theme.Font.Heavy, Theme.Style.Plain, TextAlignmentOptions.Left, acc);

            // fiyat kutusu
            var price = U.Rect("Price", rt, U.Right, new Vector2(-20f - 72f, 0f), new Vector2(144f, 126f));
            c.pricePill = U.Shape(price, Theme.AccentHi, Theme.Accent, 12f, 0f);
            c.pricePill.Chamfer = true;
            c.priceCaption = U.Caption("Caption", price, U.Top, new Vector2(0f, -26f), new Vector2(140f, 30f), "", 20f, TextAlignmentOptions.Center, Theme.Ink, 3f);
            c.priceCoin = U.Icon("Coin", price, U.Center, new Vector2(-44f, -18f), 32f, Theme.IcCoin, Theme.Ink);
            c.priceText = U.Text("Value", price, U.Center, new Vector2(14f, -16f), new Vector2(96f, 56f), 44f, Theme.Font.Title, Theme.Style.Plain, TextAlignmentOptions.Center, Theme.Ink);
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
                ApexBrake.Racing.Haptics.Pulse(0.5f);
                Tw.Kill(transform, "pop");
                Tw.Scale(transform, 1.04f, 1f, 0.35f, Ease.OutBack).SetTag("pop");
                Tw.Kill(iconDisk);
                Tw.To(iconDisk, 0.5f, k => { if (iconDisk != null) iconDisk.SetGradient(Color.Lerp(Accent.WithA(0.85f), Accent.WithA(0.2f), k), Accent.WithA(0.08f)); }, Ease.OutQuad);
                Tw.Kill(iconText.transform);
                Tw.Scale(iconText.transform, 1.25f, 1f, 0.35f, Ease.OutBack);
                FloatPlusOne();
                if (owner != null) owner.Celebrate(this);
            }
        }

        void FloatPlusOne()
        {
            var t = U.Text("Plus", transform, U.Left, new Vector2(80f, 40f), new Vector2(120f, 60f), 46f, Theme.Font.Title, Theme.Style.Shadow, TextAlignmentOptions.Center, Accent);
            t.text = "+1";
            var rt = (RectTransform)t.transform;
            var g = U.Group(t.gameObject);
            Tw.Move(rt, rt.anchoredPosition, rt.anchoredPosition + new Vector2(0f, 90f), 0.7f, Ease.OutCubic);
            Tw.Fade(g, 1f, 0f, 0.3f, Ease.InQuad, 0.4f).OnComplete(() => { if (t != null) Destroy(t.gameObject); });
        }

        /// <summary>Seviyenin toplam etkisi (yüzde).</summary>
        public static double EffectPercent(BalanceTable t, UpgradeKind k, int level)
        {
            switch (k)
            {
                case UpgradeKind.Acceleration: return (System.Math.Pow(t.EngineStep, level) - 1.0) * 100.0;
                case UpgradeKind.TopSpeed: return (System.Math.Pow(t.TopSpeedStep, level) - 1.0) * 100.0;
                case UpgradeKind.Tire: return (System.Math.Pow(t.TireStep, level) - 1.0) * 100.0;
                default: return t.IncomeStep * level * 100.0;
            }
        }

        static string Pct(double v) => "+" + (v >= 100 ? v.ToString("0", CultureInfo.InvariantCulture) : v.ToString("0.#", CultureInfo.InvariantCulture)) + "%";

        public void Refresh()
        {
            var s = GameSession.Instance;
            if (s == null) return;
            int lvl = s.State.Level(kind);
            bool maxed = Progression.IsMaxed(s.State, kind);
            bool can = Progression.CanBuy(s.State, s.Balance, kind);
            nameText.text = LanguageService.Get(Keys[(int)kind]);
            levelText.text = LanguageService.FormatUpper("upg_level", lvl);
            effectText.text = Pct(EffectPercent(s.Balance, kind, lvl));
            priceText.text = maxed ? LanguageService.GetUpper("upg_max") : MoneyFormat.Short(Progression.Cost(s.State, s.Balance, kind));
            priceCaption.text = maxed ? "" : LanguageService.GetUpper("upg_buy");
            priceCoin.gameObject.SetActive(!maxed);
            ((RectTransform)priceText.transform).anchoredPosition = maxed ? new Vector2(0f, 0f) : new Vector2(14f, -16f);
            Color fg;
            if (maxed) { pricePill.SetGradient(Theme.Hex(0x2A2414), Theme.Hex(0x1F1B10)); pricePill.SetOutline(2f, Theme.Gold.WithA(0.6f), Theme.Gold.WithA(0.2f)); fg = Theme.Gold; }
            else if (can) { pricePill.SetGradient(Theme.AccentHi, Theme.Accent); pricePill.SetOutline(2f, new Color(1f, 1f, 1f, 0.6f), Theme.AccentDeep); fg = Theme.Ink; }
            else { pricePill.SetGradient(Theme.Hex(0x232A38), Theme.Hex(0x1B212C)); pricePill.SetOutline(2f, Theme.Stroke, Theme.Stroke); fg = Theme.Text3; }
            priceText.color = fg; priceCoin.color = fg; priceCaption.color = fg.WithA(maxed || can ? 0.75f : 0.9f);
            button.interactable = can;
            nameText.color = can || maxed ? Color.white : Theme.Text2;
            if (_shownLevel >= 0 && lvl > _shownLevel)
            {
                Tw.Kill(effectText.transform);
                Tw.Scale(effectText.transform, 1.3f, 1f, 0.35f, Ease.OutBack);
            }
            _shownLevel = lvl;
        }
    }
}
