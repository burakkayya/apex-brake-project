using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Bölümler (kariyer listesi): sağdan kayarak gelen tam ekran sayfa. Üstte geri düğmesi, başlık ve kazanılan bölüm sayısı;
    /// altında kaydırmalı satırlar (1 → 10). Her satır: numara kutusu (kazanılan sarı, sıradaki vurgu çerçeveli, kilitli koyu),
    /// sınıf adı, durum satırı ve sağda durum işareti. Seçili bölümün satırı vurgu çerçeveli. Satıra dokununca seçilir ve sayfa kapanır.
    /// </summary>
    public sealed class LevelMapPanel : MonoBehaviour
    {
        const float RowH = 148f, RowGap = 12f, PadTop = 16f, PadBottom = 40f;

        MainScreen _owner;
        RectTransform _page, _content;
        CanvasGroup _pageGroup;
        ScrollRect _scroll;
        TMP_Text _title, _subtitle;
        readonly Row[] _rows = new Row[Progression.LevelsPerWorld];
        public bool IsOpen { get; private set; }

        sealed class Row
        {
            public RectTransform Rt;
            public UiShape Card, NumBox;
            public TMP_Text Num, Name, Status, Mark;
            public UiShape Tag;
            public TMP_Text TagText;
            public Button Button;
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

        static float RowY(int level) => -(PadTop + RowH * 0.5f + (level - 1) * (RowH + RowGap));

        void Build(Canvas canvas)
        {
            _page = U.Stretch("Page", canvas.transform);
            _pageGroup = U.Group(_page.gameObject);
            U.Backdrop(_page);
            var blocker = _page.gameObject.AddComponent<Image>(); blocker.color = new Color(0f, 0f, 0f, 0f);   // alttaki ekrana dokunulmasın
            var safe = U.Stretch("Safe", _page);
            var sa = Screen.safeArea;
            if (Screen.width > 0 && Screen.height > 0)
            {
                safe.anchorMin = new Vector2(sa.xMin / Screen.width, sa.yMin / Screen.height);
                safe.anchorMax = new Vector2(sa.xMax / Screen.width, sa.yMax / Screen.height);
            }

            // başlık
            U.IconButton("Back", safe, U.TopLeft, new Vector2(Theme.Gutter + 44f, -78f), 88f, Theme.IcBack, Close);
            _title = U.Text("Title", safe, U.TopLeft, new Vector2(Theme.Gutter + 110f + 300f, -66f), new Vector2(600f, 80f), 64f, Theme.Font.Title, Theme.Style.Plain, TextAlignmentOptions.Left);
            _title.characterSpacing = 2f;
            _subtitle = U.Caption("Subtitle", safe, U.TopLeft, new Vector2(Theme.Gutter + 110f + 300f, -118f), new Vector2(600f, 36f), "", 24f, TextAlignmentOptions.Left);
            var div = U.Shape("HeaderLine", safe, U.Top, new Vector2(0f, -168f), new Vector2(1000f, 2f), Theme.Stroke, Theme.Stroke, 0f);
            div.Feather = 0.5f;

            // kaydırma alanı
            var view = U.Stretch("View", safe);
            view.offsetMin = new Vector2(0f, 0f); view.offsetMax = new Vector2(0f, -176f);
            view.gameObject.AddComponent<RectMask2D>();
            var hit = view.gameObject.AddComponent<Image>(); hit.color = new Color(0, 0, 0, 0);
            _content = U.Rect("Content", view, U.Top, U.Top, Vector2.zero, new Vector2(0f, PadTop + Progression.LevelsPerWorld * (RowH + RowGap) + PadBottom));
            _content.anchorMin = new Vector2(0f, 1f); _content.anchorMax = new Vector2(1f, 1f);
            _content.sizeDelta = new Vector2(0f, _content.sizeDelta.y);
            _scroll = view.gameObject.AddComponent<ScrollRect>();
            _scroll.horizontal = false; _scroll.vertical = true; _scroll.content = _content; _scroll.viewport = view;
            _scroll.movementType = ScrollRect.MovementType.Elastic; _scroll.scrollSensitivity = 40f; _scroll.decelerationRate = 0.12f;

            for (int l = 1; l <= Progression.LevelsPerWorld; l++)
            {
                int level = l;
                var r = new Row();
                r.Rt = U.Row("Row" + l, _content, 1f, RowY(l), RowH);
                r.Card = U.Card(r.Rt, 18f, true, false);
                r.Button = r.Rt.gameObject.AddComponent<Button>();
                r.Button.targetGraphic = r.Card; r.Button.transition = Selectable.Transition.None;
                r.Rt.gameObject.AddComponent<PressFx>().pressed = 0.98f;
                r.Button.onClick.AddListener(() => Pick(level));

                var box = U.Rect("NumBox", r.Rt, U.Left, new Vector2(20f + 54f, 0f), new Vector2(108f, 108f));
                r.NumBox = U.Shape(box, Color.white, Color.white, 14f);
                r.NumBox.Chamfer = true;
                r.Num = U.Text("Num", box, U.Center, new Vector2(-2f, 2f), new Vector2(108f, 100f), 64f, Theme.Font.Title, Theme.Style.Plain);
                r.Name = U.Text("Name", r.Rt, U.Left, new Vector2(156f + 230f, 20f), new Vector2(460f, 60f), 46f, Theme.Font.Heavy, Theme.Style.Plain, TextAlignmentOptions.Left);
                Theme.Caps(r.Name, 2f);
                r.Status = U.Caption("Status", r.Rt, U.Left, new Vector2(156f + 230f, -30f), new Vector2(460f, 34f), "", 24f, TextAlignmentOptions.Left);
                var tag = U.Rect("Tag", r.Rt, U.Right, new Vector2(-30f - 100f, 0f), new Vector2(200f, 56f));
                r.Tag = U.Shape(tag, Theme.AccentHi, Theme.Accent, 10f, 10f);
                r.Tag.Chamfer = true;
                r.TagText = U.Caption("Text", tag, U.Center, new Vector2(0f, 1f), new Vector2(190f, 50f), "", 22f, TextAlignmentOptions.Center, Theme.Ink, 4f);
                r.Mark = U.Icon("Mark", r.Rt, U.Right, new Vector2(-30f - 36f, 0f), 56f, Theme.IcChevronRight, Theme.Text3);
                _rows[l - 1] = r;
            }
        }

        public void Open(int selected, int maxViewable)
        {
            gameObject.SetActive(true);
            IsOpen = true;
            Redraw(selected);
            Tw.Kill(_page); Tw.Kill(_pageGroup);
            Tw.Fade(_pageGroup, 0f, 1f, 0.2f);
            Tw.Move(_page, new Vector2(240f, 0f), Vector2.zero, 0.34f, Ease.OutCubic);
            float h = ((RectTransform)_scroll.viewport).rect.height, total = _content.rect.height;
            float y = -RowY(selected) - h * 0.5f;
            _scroll.verticalNormalizedPosition = total > h ? 1f - Mathf.Clamp01(y / (total - h)) : 1f;
            for (int i = 0; i < _rows.Length; i++) U.SlideIn(_rows[i].Rt, 0.05f + 0.025f * i, 80f);
        }

        public void Close()
        {
            if (!IsOpen) return;
            IsOpen = false;
            Tw.Kill(_page); Tw.Kill(_pageGroup);
            Tw.Fade(_pageGroup, 1f, 0f, 0.18f);
            Tw.Move(_page, Vector2.zero, new Vector2(240f, 0f), 0.2f, Ease.InQuad).OnComplete(() => { if (this != null && !IsOpen) gameObject.SetActive(false); });
        }

        void Pick(int level)
        {
            var s = GameSession.Instance;
            int max = s == null ? 1 : Mathf.Min(Progression.LevelsPerWorld, s.State.UnlockedLevel + (s.State.WorldCompleted ? 0 : 1));
            if (level > max) { Tw.Shake(_rows[level - 1].Rt, 12f, 0.3f); return; }
            _owner.Select(level);
            Close();
        }

        void Redraw(int selected)
        {
            var s = GameSession.Instance;
            int won = 0;
            for (int l = 1; l <= Progression.LevelsPerWorld; l++)
            {
                var r = _rows[l - 1];
                bool playable = s != null && Progression.CanPlay(s.State, l);
                int best = s != null ? s.State.BestRank[l - 1] : 0;
                bool done = best == 1;
                if (done) won++;
                bool current = playable && !done && s != null && l == Mathf.Min(s.State.UnlockedLevel, Progression.LevelsPerWorld);
                var cls = CarClasses.ForLevel(1, l);
                r.Name.text = LanguageService.GetUpper(cls.NameKey);
                r.Num.text = l.ToString();
                r.Tag.gameObject.SetActive(current);
                r.Mark.gameObject.SetActive(!current);
                if (!playable)
                {
                    r.NumBox.SetGradient(Theme.Hex(0x1A1F2A), Theme.Hex(0x151922)); r.NumBox.SetOutline(2f, Theme.Stroke, Theme.Stroke);
                    r.Num.color = Theme.Text3;
                    r.Name.color = Theme.Text3;
                    r.Status.text = LanguageService.GetUpper("map_locked"); r.Status.color = Theme.Text3;
                    r.Mark.text = Theme.IcLock; r.Mark.color = Theme.Text3; r.Mark.fontSize = 46f;
                }
                else if (done)
                {
                    r.NumBox.SetGradient(Theme.AccentHi, Theme.Accent); r.NumBox.SetOutline(2f, new Color(1f, 1f, 1f, 0.6f), Theme.AccentDeep);
                    r.Num.color = Theme.Ink;
                    r.Name.color = Color.white;
                    r.Status.text = LanguageService.GetUpper("map_won"); r.Status.color = Theme.Accent;
                    r.Mark.text = Theme.IcTrophy; r.Mark.color = Theme.Gold; r.Mark.fontSize = 52f;
                }
                else
                {
                    r.NumBox.SetGradient(Theme.SurfaceHi, Theme.Surface2); r.NumBox.SetOutline(2f, current ? Theme.Accent : Theme.StrokeHi, current ? Theme.AccentDeep.WithA(0.5f) : Theme.Stroke);
                    r.Num.color = Color.white;
                    r.Name.color = Color.white;
                    r.Status.text = best > 0 ? LanguageService.FormatUpper("main_best", LanguageService.Ordinal(best)) : LanguageService.GetUpper("map_open");
                    r.Status.color = best > 0 ? Theme.RankColor(best) : Theme.Text2;
                    r.Mark.text = Theme.IcChevronRight; r.Mark.color = Theme.Text3; r.Mark.fontSize = 56f;
                    r.TagText.text = LanguageService.GetUpper("map_current");
                }
                bool sel = l == selected;
                r.Card.SetGradient(sel ? Theme.Hex(0x222B3D, 0.98f) : Theme.Surface2, sel ? Theme.Hex(0x1A2231, 0.98f) : Theme.Surface);
                r.Card.SetOutline(sel ? 3f : 2f, sel ? Theme.Accent : Theme.StrokeHi, sel ? Theme.AccentDeep.WithA(0.6f) : Theme.Stroke);
            }
            _title.text = LanguageService.Get("map_title");
            _subtitle.text = LanguageService.FormatUpper("map_progress", won, Progression.LevelsPerWorld);
        }
    }
}
