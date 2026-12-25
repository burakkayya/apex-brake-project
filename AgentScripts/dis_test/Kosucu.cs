// Unity açılmadan EditMode testleri: [Test] ve [TestCase] yöntemlerini yansımayla çalıştırır.
using System; using System.IO; using System.Linq; using System.Reflection; using System.Runtime.Loader;
static class Kosucu
{
    static int Main(string[] a)
    {
        var yer = a[1].Split(';'); AssemblyLoadContext.Default.Resolving += (c, n) => { foreach (var y in yer) { var f = Path.Combine(y, n.Name + ".dll"); if (File.Exists(f)) return c.LoadFromAssemblyPath(Path.GetFullPath(f)); } return null; };
        var asm = AssemblyLoadContext.Default.LoadFromAssemblyPath(Path.GetFullPath(a[0])); string suz = a.Length > 2 ? a[2] : ""; int ok = 0, kotu = 0; var sw = System.Diagnostics.Stopwatch.StartNew();
        foreach (var t in asm.GetTypes().Where(t => t.IsPublic && !t.IsAbstract).OrderBy(t => t.Name)) foreach (var m in t.GetMethods())
        {
            var oz = m.GetCustomAttributes().Select(x => (x.GetType().Name, x)).ToList(); if (!oz.Any(x => x.Name == "TestAttribute" || x.Name == "TestCaseAttribute") || !(t.Name + "." + m.Name).Contains(suz)) continue;
            var vaka = oz.Where(x => x.Name == "TestCaseAttribute").Select(x => (object[])x.x.GetType().GetProperty("Arguments").GetValue(x.x)).ToList(); if (vaka.Count == 0) vaka.Add(null);
            foreach (var v in vaka) try
            {
                var n = Activator.CreateInstance(t); foreach (var s in t.GetMethods().Where(s => s.GetCustomAttributes().Any(x => x.GetType().Name == "SetUpAttribute"))) s.Invoke(n, null);
                m.Invoke(n, v?.Select((x, i) => x is IConvertible && m.GetParameters()[i].ParameterType is var p && !p.IsEnum && p != x.GetType() ? Convert.ChangeType(x, p) : x).ToArray()); ok++;
            }
            catch (Exception e) { var ic = e is TargetInvocationException ? e.InnerException : e; kotu++; Console.WriteLine($"KALDI {t.Name}.{m.Name}{(v == null ? "" : "(" + string.Join(",", v) + ")")}: {ic.GetType().Name} {ic.Message.Trim().Replace("\n", " ")} {ic.StackTrace?.Split('\n').FirstOrDefault(x => x.Contains(t.Name))?.Trim()}"); }
        }
        Console.WriteLine($"{ok} geçti, {kotu} kaldı, {sw.Elapsed.TotalSeconds:0.0} sn"); return kotu;
    }
}
