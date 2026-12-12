using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Track
{
    /// <summary>Tüm pist parçaları (kimliğe göre). Editor fabrikası doldurur: Apex Brake/Graybox/Parçaları Üret.</summary>
    [CreateAssetMenu(menuName = "Apex Brake/Piece Library")]
    public sealed class PieceLibrary : ScriptableObject
    {
        public List<TrackPieceAsset> pieces = new List<TrackPieceAsset>();

        public TrackPieceAsset Find(string id)
        {
            if (string.IsNullOrEmpty(id) || pieces == null) return null;
            foreach (var p in pieces)
                if (p != null && p.id == id) return p;
            return null;
        }
    }
}
