using System.IO;
using ApexBrake.Game;

namespace ApexBrake.UI
{
    /// <summary>Kayıt deposu: verilen klasördeki dosyalar. Replace hedef varsa File.Replace, yoksa File.Move.</summary>
    public sealed class FileSaveStorage : ISaveStorage
    {
        readonly string _root;
        public FileSaveStorage(string root) { _root = root; Directory.CreateDirectory(root); }
        public string Root => _root;
        string P(string n) => Path.Combine(_root, n);
        public bool Exists(string n) => File.Exists(P(n));
        public string Read(string n) => File.ReadAllText(P(n));
        public void Write(string n, string text) => File.WriteAllText(P(n), text);
        public void Replace(string from, string to)
        {
            if (File.Exists(P(to))) File.Replace(P(from), P(to), null);
            else File.Move(P(from), P(to));
        }
        public void Delete(string n) { if (File.Exists(P(n))) File.Delete(P(n)); }
    }
}
