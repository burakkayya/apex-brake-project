using System.Collections.Generic;

namespace ApexBrake.Game
{
    public sealed class LevelDef
    {
        public int World, Level;
        public IReadOnlyList<string> Pieces;

        public LevelDef(int world, int level, IReadOnlyList<string> pieces) { World = world; Level = level; Pieces = pieces; }

        public float LengthMeters
        {
            get
            {
                float sum = 0f;
                foreach (var id in Pieces) sum += PieceIds.Shape(id).Length;
                return sum;
            }
        }
    }
}
