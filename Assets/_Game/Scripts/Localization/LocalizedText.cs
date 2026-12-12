using TMPro;
using UnityEngine;

namespace ApexBrake.Localization
{
    /// <summary>Aynı nesnedeki TMP metnini bir anahtarla sürer (isteğe bağlı biçim argümanlarıyla); dil değişince yeniler.</summary>
    [RequireComponent(typeof(TMP_Text))]
    public sealed class LocalizedText : MonoBehaviour
    {
        public string key;
        object[] _args = new object[0];
        TMP_Text _text;

        public void Set(string newKey, params object[] args)
        {
            key = newKey;
            _args = args ?? new object[0];
            Refresh();
        }

        void Awake() => _text = GetComponent<TMP_Text>();
        void OnEnable() { LanguageService.Changed += Refresh; Refresh(); }
        void OnDisable() => LanguageService.Changed -= Refresh;

        public void Refresh()
        {
            if (_text == null) _text = GetComponent<TMP_Text>();
            if (_text == null || string.IsNullOrEmpty(key)) return;
            _text.text = _args.Length > 0 ? LanguageService.Format(key, _args) : LanguageService.Get(key);
        }
    }
}
