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
            b.Append("\"UnlockedLevel\":").Append(s.UnlockedLevel.ToString(Inv)).Append(',');
            b.Append("\"WorldCompleted\":").Append(s.WorldCompleted ? "true" : "false").Append(',');
            b.Append("\"UpgradeLevels\":").Append(Arr(s.UpgradeLevels)).Append(',');
            b.Append("\"Language\":\"").Append(Escape(s.Language ?? "")).Append("\",");
            b.Append("\"RacesPlayed\":").Append(s.RacesPlayed.ToString(Inv)).Append(',');
            b.Append("\"TutorialDone\":").Append(s.TutorialDone ? "true" : "false").Append(',');
            b.Append("\"BestRank\":").Append(Arr(s.BestRank));
            // öteki dünyalar (yalnız ilerleme olanlar): [dünya, açık bölüm, bitti, ivme, hız, lastik, en iyi sıralar…]
            var w = new List<string>();
            for (int i = 0; i < s.Worlds.Length; i++)
            {
                var p = s.Worlds[i];
                if (i + 1 == s.World || p.IsNew) continue;
                var a = new int[6 + p.BestRank.Length];
                a[0] = i + 1; a[1] = p.UnlockedLevel; a[2] = p.Completed ? 1 : 0;
                for (int k = 0; k < 3; k++) a[3 + k] = p.UpgradeLevels[k];
                p.BestRank.CopyTo(a, 6);
                w.Add(Arr(a));
            }
            if (w.Count > 0) b.Append(",\"Worlds\":[").Append(string.Join(",", w)).Append(']');
            b.Append('}');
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
            if (!GetInt(obj, "Version", out s.Version) || s.Version < 1 || s.Version > GameState.CurrentVersion) return false;
            if (!GetLong(obj, "Money", out s.Money) || s.Money < 0) return false;
            if (!GetInt(obj, "World", out int world) || world < 1 || world > s.Worlds.Length) return false;
            s.World = world;
            if (!GetInt(obj, "UnlockedLevel", out int unlocked) || unlocked < 1 || unlocked > Progression.LevelsPerWorld) return false;
            s.UnlockedLevel = unlocked;
            if (!obj.TryGetValue("WorldCompleted", out var wc) || !(wc is bool wcb)) return false;
            s.WorldCompleted = wcb;
            if (!GetArr(obj, "UpgradeLevels", 4, 0, BalanceTable.MaxUpgradeLevel, out var ups)) return false;
            s.UpgradeLevels = ups;
            if (!obj.TryGetValue("Language", out var lang) || !(lang is string ls) || (ls != "" && ls != "tr" && ls != "en")) return false;
            s.Language = ls;
            if (!GetInt(obj, "RacesPlayed", out s.RacesPlayed) || s.RacesPlayed < 0) return false;
            if (obj.TryGetValue("TutorialDone", out var td)) { if (!(td is bool tdb)) return false; s.TutorialDone = tdb; }
            if (!GetArr(obj, "BestRank", Progression.LevelsPerWorld, 0, 5, out var best)) return false;
            s.BestRank = best;
            if (obj.TryGetValue("Worlds", out var ws) && !ReadWorlds(ws, s)) return false;
            state = s;
            return true;
        }

        static bool ReadWorlds(object o, GameState s)
        {
            if (!(o is List<object> list)) return false;
            foreach (var x in list)
            {
                if (!(x is List<object> a) || a.Count != 6 + Progression.LevelsPerWorld) return false;
                var v = new int[a.Count];
                for (int i = 0; i < v.Length; i++) { if (!(a[i] is long l) || l < 0 || l > BalanceTable.MaxUpgradeLevel) return false; v[i] = (int)l; }
                if (v[0] < 1 || v[0] > s.Worlds.Length || v[0] == s.World || v[1] < 1 || v[1] > Progression.LevelsPerWorld || v[2] > 1) return false;
                var p = s.Worlds[v[0] - 1];
                p.UnlockedLevel = v[1]; p.Completed = v[2] == 1;
                for (int k = 0; k < 3; k++) p.UpgradeLevels[k] = v[3 + k];
                for (int k = 0; k < p.BestRank.Length; k++) { if (v[6 + k] > 5) return false; p.BestRank[k] = v[6 + k]; }
            }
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
