namespace ApexBrake.Game
{
    public enum ShapeKind { Straight, Narrow, Corner, Ramp, Bump }

    /// <summary>Parçanın yatay düzlemdeki şekli. Length yay uzunluğudur (m); TurnDeg + sağa, − sola.</summary>
    public readonly struct PieceShape
    {
        public readonly ShapeKind Kind;
        public readonly float Length;
        public readonly float TurnDeg;
        public readonly float Radius;
        public readonly int LaneCount;

        public PieceShape(ShapeKind kind, float length, float turnDeg = 0f, float radius = 0f, int laneCount = 5)
        {
            Kind = kind; Length = length; TurnDeg = turnDeg; Radius = radius; LaneCount = laneCount;
        }

        /// <summary>Engel: viraj, rampa, tümsek ve daralma (daralma düz sayılmaz).</summary>
        public bool IsObstacle => Kind != ShapeKind.Straight;
    }
}
