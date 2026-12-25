using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace ApexBrake.Game
{
    /// <summary>
    /// Kayıt biçimi: elle üretilen/çözülen düz JSON. Yazma önce geçici dosyaya, sonra yerine geçirme (yarıda kesilen yazma
    /// eski kaydı bozmaz). Okumada geçersiz kayıt yedeklenir ve yeni durumla başlanır; ana dosya yoksa ama geçici dosya
    /// geçerliyse (değiştirme yarıda kalmış) o kullanılır.
    /// </summary>
    public static class SaveCodec
    {
        public const string FileName = "save.json", TempName = "save.tmp", BackupName = "save.bad";
        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;

        public static string ToJson(GameState s)
        {
            var b = new StringBuilder();
            b.Append('{');
            b.Append("\"Version\":").Append(s.Version.ToString(Inv)).Append(',');
            b.Append("\"Money\":").Append(s.Money.ToString(Inv)).Append(',');
            b.Append("\"World\":").Append(s.World.ToString(Inv)).Append(',');
            b.Append("\"Car\":").Append(s.Car.ToString(Inv)).Append(',');
            b.Append("\"Upgrades\":").Append(Arr(s.UpgradeLevels)).Append(',');
            b.Append("\"Language\":\"").Append(Escape(s.Language ?? "")).Append("\",");
            b.Append("\"RacesPlayed\":").Append(s.RacesPlayed.ToString(Inv)).Append(',');
            b.Append("\"TutorialDone\":").Append(s.TutorialDone ? "true" : "false").Append(',');
            b.Append("\"Daily\":").Append(Arr(s.Daily.ToArray())).Append(',');
            // ilerleme olan dünyalar: [dünya, açık bölüm, bitti, sıralar…, yıldızlar…, süreler…]
            var w = new List<string>();
            for (int i = 0; i < s.Worlds.Length; i++)
            {
                var p = s.Worlds[i]; const int L = Progression.LevelsPerWorld;
                if (p.IsNew) continue;
                var a = new int[3 + 3 * L];
                a[0] = i + 1; a[1] = p.UnlockedLevel; a[2] = p.Completed ? 1 : 0;
                p.BestRank.CopyTo(a, 3); p.Stars.CopyTo(a, 3 + L); p.BestTime.CopyTo(a, 3 + 2 * L);
                w.Add(Arr(a));
            }
            b.Append("\"Worlds\":[").Append(string.Join(",", w)).Append("]}");
            return b.ToString();
        }

        static string Arr(int[] a)
        {
            var b = new StringBuilder("[");
            for (int i = 0; i < a.Length; i++) { if (i > 0) b.Append(','); b.Append(a[i].ToString(Inv)); }
            return b.Append(']').ToString();
        }

        static string Escape(string s) => s.Replace("\\", "\\\\").Replace("\"", "\\\"");

        public static bool TryFromJson(string json, out GameState state)
        {
            state = null;
            if (string.IsNullOrWhiteSpace(json)) return false;
            Dictionary<string, object> obj;
            try { obj = new Parser(json).ParseObject(); }
            catch (FormatException) { return false; }
            catch (OverflowException) { return false; }

            var s = new GameState();
            if (!GetInt(obj, "Version", out int version) || version < 1 || version > GameState.CurrentVersion) return false;
            if (!GetLong(obj, "Money", out s.Money) || s.Money < 0) return false;
            if (!GetInt(obj, "World", out int world) || world < 1 || world > s.Worlds.Length) return false;
            s.World = world;
            if (!obj.TryGetValue("Language", out var lang) || !(lang is string ls) || (ls != "" && ls != "tr" && ls != "en")) return false;
            s.Language = ls;
            if (!GetInt(obj, "RacesPlayed", out s.RacesPlayed) || s.RacesPlayed < 0) return false;
            if (obj.TryGetValue("TutorialDone", out var td)) { if (!(td is bool tdb)) return false; s.TutorialDone = tdb; }
            if (version == 1) { if (!ReadV1(obj, s)) return false; state = s; return true; }

            if (!GetArr(obj, "Upgrades", 4, 0, BalanceTable.MaxUpgradeLevel, out s.UpgradeLevels)) return false;
            if (!GetArr(obj, "Daily", DailyState.Fields, 0, int.MaxValue, out var daily)) return false;
            s.Daily = DailyState.From(daily);
            if (!obj.TryGetValue("Worlds", out var ws) || !(ws is List<object> list) || !ReadWorlds(list, s)) return false;
            if (!GetInt(obj, "Car", out s.Car)) return false;
            if (!Cars.Owned(s, s.Car)) s.Car = 0;
            state = s;
            return true;
        }

        static bool ReadWorlds(List<object> list, GameState s)
        {
            const int L = Progression.LevelsPerWorld; var seen = new HashSet<int>();
            foreach (var x in list)
            {
                if (!Ints(x, 3 + 3 * L, int.MaxValue, out var v)) return false;
                if (v[0] < 1 || v[0] > s.Worlds.Length || !seen.Add(v[0]) || v[1] < 1 || v[1] > L || v[2] > 1) return false;
                var p = s.Worlds[v[0] - 1]; p.UnlockedLevel = v[1]; p.Completed = v[2] == 1;
                for (int k = 0; k < L; k++)
                {
                    if (v[3 + k] > 5 || v[3 + L + k] > Goals.All) return false;
                    p.BestRank[k] = v[3 + k]; p.Stars[k] = v[3 + L + k]; p.BestTime[k] = v[3 + 2 * L + k];
                }
            }
            return true;
        }

        /// <summary>
        /// İlk sürümün kaydı: açılan bölümler ve sıralar aynen, kazanılan bölümlere birinci yıldız. Eski yükseltmeler dünya başınaydı ve küçük
        /// adımlıydı; en az aynı güce denk gelen yeni seviye, ya da daha yüksekse oyuncunun geldiği yerin ortalaması verilir. Para yeni ölçeğe sığdırılır.
        /// </summary>
        static bool ReadV1(Dictionary<string, object> obj, GameState s)
        {
            const int L = Progression.LevelsPerWorld, eskiAzami = 200;
            if (!GetInt(obj, "UnlockedLevel", out int unlocked) || unlocked < 1 || unlocked > L) return false;
            if (!obj.TryGetValue("WorldCompleted", out var wc) || !(wc is bool wcb)) return false;
            if (!GetArr(obj, "UpgradeLevels", 4, 0, eskiAzami, out var eski)) return false;
            if (!GetArr(obj, "BestRank", L, 0, 5, out var best)) return false;
            s.UnlockedLevel = unlocked; s.WorldCompleted = wcb; s.BestRank = best;
            if (obj.TryGetValue("Worlds", out var ws))
            {
                if (!(ws is List<object> list)) return false;
                foreach (var x in list)
                {
                    if (!Ints(x, 6 + L, eskiAzami, out var v) || v[0] < 1 || v[0] > s.Worlds.Length || v[0] == s.World || v[1] < 1 || v[1] > L || v[2] > 1) return false;
                    var p = s.Worlds[v[0] - 1]; p.UnlockedLevel = v[1]; p.Completed = v[2] == 1;
                    for (int k = 0; k < L; k++) { if (v[6 + k] > 5) return false; p.BestRank[k] = v[6 + k]; }
                }
            }
            int w = 1, l = 1;
            for (int i = 0; i < s.Worlds.Length; i++)
            {
                var p = s.Worlds[i]; for (int k = 0; k < L; k++) if (p.BestRank[k] == 1) p.Stars[k] = Goals.Win;
                if (Progression.WorldOpen(s, i + 1)) { w = i + 1; l = p.UnlockedLevel; }
            }
            var t = new BalanceTable(); int sv = (int)Math.Round(Economy.ExpectedLevel(t, w, l));
            double[] eskiAdim = { 1.03, 1.02, 1.02 }, yeniAdim = { t.EngineStep, t.TopSpeedStep, t.TireStep };   // dördüncü eski yükseltme (Gelir) kalktı; Enerji, ötekilerin ortalamasıyla başlar
            for (int k = 0; k < 4; k++) s.UpgradeLevels[k] = Math.Min(BalanceTable.MaxUpgradeLevel, Math.Max(sv, k < 3 ? (int)Math.Round(eski[k] * Math.Log(eskiAdim[k]) / Math.Log(yeniAdim[k])) : (int)Math.Round((s.UpgradeLevels[0] + s.UpgradeLevels[1] + s.UpgradeLevels[2]) / 3.0)));
            s.Money = Math.Min(s.Money, 10 * Economy.LevelBaseReward(t, w, l));
            return true;
        }

        static bool Ints(object o, int len, int max, out int[] v)
        {
            v = null; if (!(o is List<object> a) || a.Count != len) return false;
            v = new int[len];
            for (int i = 0; i < len; i++) { if (!(a[i] is long l) || l < 0 || l > max) return false; v[i] = (int)l; }
            return true;
        }

        static bool GetLong(Dictionary<string, object> o, string k, out long v)
        {
            v = 0;
            if (!o.TryGetValue(k, out var x) || !(x is long l)) return false;
            v = l; return true;
        }

        static bool GetInt(Dictionary<string, object> o, string k, out int v)
        {
            v = 0;
            if (!GetLong(o, k, out long l) || l < int.MinValue || l > int.MaxValue) return false;
            v = (int)l; return true;
        }

        static bool GetArr(Dictionary<string, object> o, string k, int len, int min, int max, out int[] v)
        {
            v = null;
            if (!o.TryGetValue(k, out var x) || !(x is List<object> list) || list.Count != len) return false;
            v = new int[len];
            for (int i = 0; i < len; i++)
            {
                if (!(list[i] is long l) || l < min || l > max) return false;
                v[i] = (int)l;
            }
            return true;
        }

        public static GameState Load(ISaveStorage st)
        {
            if (st.Exists(FileName))
            {
                string text = null;
                try { text = st.Read(FileName); } catch (Exception) { }
                if (TryFromJson(text, out var s)) return s;
                try { if (text != null) st.Write(BackupName, text); st.Delete(FileName); } catch (Exception) { }
            }
            if (st.Exists(TempName))
            {
                try { if (TryFromJson(st.Read(TempName), out var t)) return t; } catch (Exception) { }
            }
            return new GameState();
        }

        public static void Save(ISaveStorage st, GameState s)
        {
            st.Write(TempName, ToJson(s));
            st.Replace(TempName, FileName);
        }

        /// <summary>Düz JSON ayrıştırıcı: nesne, dizi, tamsayı, dize, true/false/null.</summary>
        sealed class Parser
        {
            readonly string _s; int _i;
            public Parser(string s) { _s = s; }

            public Dictionary<string, object> ParseObject()
            {
                Ws();
                var o = (Dictionary<string, object>)Value();
                Ws();
                if (_i != _s.Length) throw new FormatException("artık karakter");
                return o ?? throw new FormatException("nesne değil");
            }

            object Value()
            {
                Ws();
                if (_i >= _s.Length) throw new FormatException("beklenmeyen son");
                char c = _s[_i];
                if (c == '{') return Obj();
                if (c == '[') return List();
                if (c == '"') return Str();
                if (c == 't') { Lit("true"); return true; }
                if (c == 'f') { Lit("false"); return false; }
                if (c == 'n') { Lit("null"); return null; }
                return Num();
            }

            Dictionary<string, object> Obj()
            {
                var o = new Dictionary<string, object>();
                _i++; Ws();
                if (Peek('}')) { _i++; return o; }
                while (true)
                {
                    Ws(); string k = Str(); Ws(); Expect(':');
                    o[k] = Value(); Ws();
                    if (Peek(',')) { _i++; continue; }
                    Expect('}'); return o;
                }
            }

            List<object> List()
            {
                var l = new List<object>();
                _i++; Ws();
                if (Peek(']')) { _i++; return l; }
                while (true)
                {
                    l.Add(Value()); Ws();
                    if (Peek(',')) { _i++; continue; }
                    Expect(']'); return l;
                }
            }

            string Str()
            {
                Expect('"');
                var b = new StringBuilder();
                while (_i < _s.Length && _s[_i] != '"')
                {
                    if (_s[_i] == '\\' && _i + 1 < _s.Length) { _i++; b.Append(_s[_i] == 'n' ? '\n' : _s[_i]); }
                    else b.Append(_s[_i]);
                    _i++;
                }
                Expect('"');
                return b.ToString();
            }

            object Num()
            {
                int st = _i;
                if (Peek('-')) _i++;
                while (_i < _s.Length && char.IsDigit(_s[_i])) _i++;
                bool frac = false;
                if (Peek('.') || Peek('e') || Peek('E'))
                {
                    frac = true;
                    while (_i < _s.Length && "0123456789.eE+-".IndexOf(_s[_i]) >= 0) _i++;
                }
                var t = _s.Substring(st, _i - st);
                if (t.Length == 0 || t == "-") throw new FormatException("sayı değil");
                if (frac) return double.Parse(t, NumberStyles.Float, Inv);
                return long.Parse(t, NumberStyles.AllowLeadingSign, Inv);
            }

            void Lit(string w) { if (string.CompareOrdinal(_s, _i, w, 0, w.Length) != 0) throw new FormatException(w); _i += w.Length; }
            void Expect(char c) { if (!Peek(c)) throw new FormatException("'" + c + "' bekleniyordu"); _i++; }
            bool Peek(char c) => _i < _s.Length && _s[_i] == c;
            void Ws() { while (_i < _s.Length && char.IsWhiteSpace(_s[_i])) _i++; }
        }
    }
}
