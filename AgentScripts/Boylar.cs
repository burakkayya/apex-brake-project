using System.Linq;
using ApexBrake.Dunya;
using ApexBrake.Game;
/// 85 arabanın oyundaki boyutları (en, boy, uzunluk): Logs/boylar.txt
public static class Boylar
{
    public static string Yaz()
    {
        var sb = new System.Text.StringBuilder(); for (int w = 1; w <= LevelCatalog.WorldCount; w++) using (var p = DunyaPaketi.Yukle(w)) for (int i = 0; i < Cars.PerWorld; i++) { var b = p.Araba(i).Boyut; sb.Append($"{p.Anahtar};{i};{b.x:0.00};{b.y:0.00};{b.z:0.00}\n"); }
        System.IO.File.WriteAllText("Logs/boylar.txt", sb.ToString()); return "tamam";
    }
}
