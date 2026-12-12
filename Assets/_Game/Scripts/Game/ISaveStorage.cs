namespace ApexBrake.Game
{
    /// <summary>Kayıt deposu (dosya sistemi ya da testte bellek). Replace: hedef varsa değiştirir, yoksa taşır.</summary>
    public interface ISaveStorage
    {
        bool Exists(string name);
        string Read(string name);
        void Write(string name, string text);
        void Replace(string from, string to);
        void Delete(string name);
    }
}
