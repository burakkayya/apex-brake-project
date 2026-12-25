using UnityEngine;
using System.Text;
using ApexBrake.Dunya;
/// 85 arabanın model ölçüleri (tekersiz/tekerli kutu, teker çapı): Logs/olcum/boyut.csv
public static class Boyut
{
    public static string Yaz()
    {
        var sb = new StringBuilder("dunya,no,ad,boy,en,yuk,teker,iz\n");
        for (int w = 1; w <= 17; w++) using (var p = DunyaPaketi.Yukle(w)) for (int i = 0; i < 5; i++)
        {
            var m = p.Araba(i); bool ilk = true; var b = new Bounds(); float r = p.Arabalar[i].TekerYaricapi, iz = 0;
            foreach (var q in m.Parcalar) { var k = q.Mesh.bounds; k.center += q.Pivot; if (ApexBrake.Racing.CarSkin.IsTire(q.Ad)) { iz = Mathf.Max(iz, Mathf.Abs(k.max.x)); continue; } if (ilk) { b = k; ilk = false; } else b.Encapsulate(k); }
            sb.Append(System.FormattableString.Invariant($"{w},{i},{p.Arabalar[i].Anahtar},{b.size.z:0.00},{b.size.x:0.00},{b.size.y:0.00},{r * 2:0.00},{iz * 2:0.00}\n"));
        }
        System.IO.Directory.CreateDirectory("Logs/olcum"); System.IO.File.WriteAllText("Logs/olcum/boyut.csv", sb.ToString()); return "tamam";
    }
}
