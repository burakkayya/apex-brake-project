using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Bölüm haritası: aşağıdan kayarak açılan kaydırmalı yol. Bölümler alttan (1) yukarıya (10) zikzak dizilir; geçilenler altın
    /// (en iyi sıra yazılı), sıradaki turuncu ve nabız atar, kilitliler koyu ve kilitli. Bir bölüme dokununca seçilir ve harita kapanır.
    /// </summary>
    public sealed class LevelMapPanel : MonoBehaviour
    {
        const float NodeGap = 300f, Amp = 230f, Top = 260f, Bottom = 220f;

        MainScreen _owner;
        RectTransform _root, _sheet, _content;
        CanvasGroup _dim;
        ScrollRect _scroll;
        TMP_Text _title;
        readonly Node[] _nodes = new Node[Progression.LevelsPerWorld];
        public bool IsOpen { get; private set; }

        sealed class Node
        {
            public RectTransform Rt, Body;
            public UiShape Disk;
            public TMP_Text Num, Icon, Caption, Badge;
            public Button Button;
            public Pulse Pulse;
        }

        public static LevelMapPanel Create(Transform parent, MainScreen owner)
        {
            var canvas = U.Canvas("MapCanvas", parent, 20);
            var p = canvas.gameObject.AddComponent<LevelMapPanel>();
            p._owner = owner;
            p.Build(canvas);
            canvas.gameObject.SetActive(false);
            return p;
        }

        static Vector2 NodePos(int level) => new Vector2(Mathf.Sin((level - 1) * 1.15f) * Amp, Bottom + (level - 1) * NodeGap);

        void Build(Canvas canvas)
        {
            _root = U.SafeArea(canvas);
            var dimRt = U.Stretch("Dim", canvas.transform);
            dimRt.SetAsFirstSibling();
            var dimImg = U.Shape(dimRt, new Color(0.02f, 0.02f, 0.08f, 0.78f), new Color(0.02f, 0.02f, 0.08f, 0.88f), 0f, 0f, true);
            dimImg.Feather = 0f;
            dimRt.gameObject.AddComponent<Button>().onClick.AddListener(Close);
            _dim = U.Group(dimRt.gameObject);

            _sheet = U.Rect("Sheet", _root, U.Bottom, new Vector2(0f, 0f), new Vector2(1040f, 1640f));
            _sheet.pivot = U.Bottom;
            var sheetShape = U.Panel(_sheet, 48f, 0f, true);
            sheetShape.SetGradient(Theme.Hex(0x23206E, 0.98f), Theme.Hex(0x0E1238, 0.98f));

            _title = U.Text("Title", _sheet, U.Top, new Vector2(0f, -80f), new Vector2(700f, 110f), 84f, Theme.Font.Title, Theme.Style.Outline);
            U.Button("Close", _sheet, U.TopRight, new Vector2(-80f, -80f), new Vector2(100f, 100f), BtnStyle.Danger, null, Theme.IcClose, 60f, 0f, 50f, Close);

            // kaydırma alanı
            var view = U.Rect("View", _sheet, U.Center, new Vector2(0f, -60f), new Vector2(1000f, 1420f));
            view.gameObject.AddComponent<RectMask2D>();
            var hit = view.gameObject.AddComponent<Image>(); hit.color = new Color(0, 0, 0, 0);
            _content = U.Rect("Content", view, U.Bottom, Vector2.zero, new Vector2(1000f, Bottom + NodeGap * (Progression.LevelsPerWorld - 1) + Top));
            _content.pivot = U.Bottom;
            _scroll = view.gameObject.AddComponent<ScrollRect>();
            _scroll.horizontal = false; _scroll.vertical = true; _scroll.content = _content; _scroll.viewport = view;
            _scroll.movementType = ScrollRect.MovementType.Elastic; _scroll.scrollSensitivity = 40f;

            // yol parçaları
            for (int l = 1; l < Progression.LevelsPerWorld; l++)
            {
                Vector2 a = NodePos(l), b = NodePos(l + 1);
                int dots = 7;
                for (int k = 1; k < dots; k++)
                {
                    Vector2 p = Vector2.Lerp(a, b, k / (float)dots);
                    var d = U.Rect("Dot", _content, U.Bottom, p, new Vector2(18f, 18f));
                    d.pivot = U.Center;
                    U.Shape(d, new Color(1f, 1f, 1f, 0.35f), new Color(1f, 1f, 1f, 0.2f), 9f);
                }
            }
            for (int l = 1; l <= Progression.LevelsPerWorld; l++)
            {
                int level = l;
                var n = new Node();
                n.Rt = U.Rect("Node" + l, _content, U.Bottom, NodePos(l), new Vector2(170f, 170f));
                n.Rt.pivot = U.Center;
                n.Body = U.Stretch("Body", n.Rt);
                n.Disk = U.Shape(n.Body, Color.white, Color.white, 85f, 0f, true);
                n.Disk.Outline = 6f; n.Disk.Gloss = 1f;
                n.Disk.SetShadow(22f, new Vector2(0f, -10f), Theme.Shadow);
                n.Button = n.Rt.gameObject.AddComponent<Button>();
                n.Button.targetGraphic = n.Disk; n.Button.transition = Selectable.Transition.None;
                n.Rt.gameObject.AddComponent<PressFx>();
                n.Button.onClick.AddListener(() => Pick(level));
                n.Num = U.Text("Num", n.Body, U.Center, new Vector2(0f, 4f), new Vector2(150f, 120f), 86f, Theme.Font.Title, Theme.Style.Outline);
                n.Icon = U.Icon("Icon", n.Body, U.Center, Vector2.zero, 80f, Theme.IcLock, new Color(1f, 1f, 1f, 0.7f));
                float side = NodePos(l).x > 0f ? -1f : 1f;
                n.Caption = U.Text("Caption", n.Rt, U.Center, new Vector2(side * 250f, 14f), new Vector2(300f, 56f), 40f, Theme.Font.Heavy, Theme.Style.Shadow,
                    side < 0 ? TextAlignmentOptions.Right : TextAlignmentOptions.Left);
                n.Badge = U.Text("Badge", n.Rt, U.Center, new Vector2(side * 250f, -36f), new Vector2(300f, 48f), 34f, Theme.Font.Body, Theme.Style.Plain,
                    side < 0 ? TextAlignmentOptions.Right : TextAlignmentOptions.Left, Theme.Muted);
                _nodes[l - 1] = n;
            }
        }

        public void Open(int selected, int maxViewable)
        {
            gameObject.SetActive(true);
            IsOpen = true;
            Redraw(selected, maxViewable);
            Tw.Fade(_dim, 0f, 1f, 0.25f);
            Tw.Move(_sheet, new Vector2(0f, -1700f), Vector2.zero, 0.45f, Ease.OutBack);
            float h = ((RectTransform)_scroll.viewport).rect.height, total = _content.rect.height;
            float y = NodePos(selected).y;
            _scroll.verticalNormalizedPosition = total > h ? Mathf.Clamp01((y - h * 0.5f) / (total - h)) : 0f;
            for (int i = 0; i < _nodes.Length; i++) Tw.Scale(_nodes[i].Rt, 0.3f, 1f, 0.4f, Ease.OutBack, 0.12f + 0.035f * i);
        }

        public void Close()
        {
            if (!IsOpen) return;
            IsOpen = false;
            Tw.Fade(_dim, 1f, 0f, 0.2f);
            Tw.Move(_sheet, Vector2.zero, new Vector2(0f, -1700f), 0.3f, Ease.InBack).OnComplete(() => { if (this != null) gameObject.SetActive(false); });
        }

        void Pick(int level)
        {
            var s = GameSession.Instance;
            int max = s == null ? 1 : Mathf.Min(Progression.LevelsPerWorld, s.State.UnlockedLevel + (s.State.WorldCompleted ? 0 : 1));
            if (level > max) { Tw.Shake(_nodes[level - 1].Rt); return; }
            _owner.Select(level);
            Close();
        }

        void Redraw(int selected, int maxViewable)
        {
            _title.text = LanguageService.Get("map_title");
            var s = GameSession.Instance;
            for (int l = 1; l <= Progression.LevelsPerWorld; l++)
            {
                var n = _nodes[l - 1];
                bool playable = s != null && Progression.CanPlay(s.State, l);
                int best = s != null ? s.State.BestRank[l - 1] : 0;
                bool done = best == 1;
                bool current = playable && !done && s != null && l == Mathf.Min(s.State.UnlockedLevel, Progression.LevelsPerWorld);
                var cls = CarClasses.ForLevel(1, l);
                n.Caption.text = LanguageService.Get(cls.NameKey);
                if (!playable)
                {
                    n.Disk.SetGradient(Theme.Hex(0x3B4270), Theme.Hex(0x232850)); n.Disk.OutlineColor = new Color(1f, 1f, 1f, 0.12f);
                    n.Num.text = ""; n.Icon.text = Theme.IcLock; n.Icon.gameObject.SetActive(true);
                    n.Badge.text = LanguageService.Get("map_locked"); n.Badge.color = Theme.Dim; n.Caption.color = Theme.Dim;
                }
                else if (done)
                {
                    n.Disk.SetGradient(Theme.Hex(0xFFE27A), Theme.Hex(0xE09A1E)); n.Disk.OutlineColor = new Color(1f, 1f, 1f, 0.8f);
                    n.Num.text = l.ToString(); n.Icon.gameObject.SetActive(false);
                    n.Badge.text = Theme.IcStar; Theme.Apply(n.Badge, Theme.Font.Icons); n.Badge.color = Theme.Gold; n.Caption.color = Color.white;
                }
                else
                {
                    n.Disk.SetGradient(Theme.AccentHot, Theme.Accent); n.Disk.OutlineColor = new Color(1f, 0.95f, 0.7f, 0.9f);
                    n.Num.text = l.ToString(); n.Icon.gameObject.SetActive(false);
                    Theme.Apply(n.Badge, Theme.Font.Body);
                    n.Badge.text = best > 0 ? LanguageService.Format("main_best", LanguageService.Ordinal(best)) : current ? LanguageService.Get("map_current") : "";
                    n.Badge.color = Theme.AccentHot; n.Caption.color = Color.white;
                }
                if (!done && playable) Theme.Apply(n.Badge, Theme.Font.Body);
                if (n.Pulse == null) { n.Pulse = n.Body.gameObject.AddComponent<Pulse>(); n.Pulse.amount = 0.07f; }
                n.Pulse.enabled = current;
                n.Disk.Outline = l == selected ? 10f : 6f;
                if (l == selected) n.Disk.OutlineColor = Theme.Cyan;
            }
        }
    }
}
