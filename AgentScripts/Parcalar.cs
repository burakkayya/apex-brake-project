/// <summary>Pist parçalarını (yol, gevşek kenar, çarpışma meshleri) yeniden üretir.</summary>
public static class Parcalar
{
    public static string Uret() { ApexBrake.Editor.GrayboxPieceFactory.Generate(); return "tamam"; }
}
