using ApexBrake.Game; using System.Text;
/// Bir pistin parçalarını mesafeleriyle listeler (a-b metre arası).
public static class Pist
{
    public static string Yaz(int w, int l, double a, double b)
    {
        var s = new StringBuilder(); double d = 0;
        foreach (var p in LevelCatalog.Get(w, l).Pieces) { var q = PieceIds.Shape(p); if (d + q.Length >= a && d <= b) s.Append($"{d:0}-{d + q.Length:0} {p} | "); d += q.Length; }
        return s.ToString();
    }
}
