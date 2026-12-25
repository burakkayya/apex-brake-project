using UnityEditor;
/// Düzenleyiciyi sonraki karede kapatır.
public static class Kapat { public static string Et() { EditorApplication.delayCall += () => EditorApplication.Exit(0); return "kapaniyor"; } }
