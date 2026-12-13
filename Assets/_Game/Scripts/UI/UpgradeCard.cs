using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Game;
using ApexBrake.Localization;

namespace ApexBrake.UI
{
    /// <summary>Yükseltme kartı: ad, seviye, fiyat. Para yetiyorsa canlı ve dokunulabilir; yetmiyorsa soluk ve fiyat kırmızı; tavanda MAKS.</summary>
    public sealed class UpgradeCard : MonoBehaviour
    {
        public UpgradeKind kind;
        public Button button;
        public Image background;
        public TMP_Text nameText, levelText, priceText;
        public Color activeColor = new Color(0.16f, 0.45f, 0.85f, 0.95f);
        public Color inactiveColor = new Color(0.2f, 0.22f, 0.26f, 0.85f);

        float _pop;
        static readonly string[] Keys = { "upg_accel", "upg_speed", "upg_tire", "upg_income" };

        public bool Interactable => button != null && button.interactable;

        public void Bind(UpgradeKind k)
        {
            kind = k;
            if (button != null) button.onClick.AddListener(OnTap);
        }

        void OnTap()
        {
            var s = GameSession.Instance;
            if (s != null && s.TryBuy(kind)) { _pop = 1f; ApexBrake.Racing.UiSound.Play(ApexBrake.Racing.SfxSynth.Purchase(), 0.8f); }
            else ApexBrake.Racing.UiSound.Play(ApexBrake.Racing.SfxSynth.Click(), 0.4f);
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
            priceText.text = maxed ? LanguageService.Get("upg_max") : "$ " + MoneyFormat.Short(Progression.Cost(s.State, s.Balance, kind));
            priceText.color = maxed || can ? Color.white : new Color(1f, 0.35f, 0.3f);
            background.color = can ? activeColor : inactiveColor;
            button.interactable = can;
            var g = GetComponent<CanvasGroup>();
            if (g != null) g.alpha = can || maxed ? 1f : 0.65f;
        }

        void Update()
        {
            if (_pop <= 0f) return;
            _pop = Mathf.MoveTowards(_pop, 0f, Time.unscaledDeltaTime * 4f);
            transform.localScale = Vector3.one * (1f + 0.12f * Mathf.Sin(_pop * Mathf.PI));
        }
    }
}
