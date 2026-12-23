using UnityEngine;

namespace YmirLand
{
    [ExecuteAlways, DisallowMultipleComponent]
    public sealed class TerrainGrid : MonoBehaviour
    {
        public Terrain[] tiles;
        public string frameId;
        public int columns;
        public int rows;
        public bool worldMode, fullCell;
        [HideInInspector] public bool roadsLevelled;
        [HideInInspector] public GameObject roadNetwork;   // Arcade Road Builder network shaping this terrain
        public int cellX, cellSouth, cellWidth;
        [HideInInspector] public TerrainGrid west, north, east, south;

        public Vector3 RelativeOffset(TerrainGrid origin)
        {
            if (!origin || !worldMode || !origin.worldMode || cellWidth != origin.cellWidth)
                throw new System.ArgumentException("A matching world origin is required.");
            return new Vector3((float)(((long)cellX-origin.cellX)*cellWidth), 0,
                               (float)(((long)origin.cellSouth-cellSouth)*cellWidth));
        }

        public Terrain At(int x, int row)
        {
            if (x < 0 || x >= columns || row < 0 || row >= rows) return null;
            return tiles[row * columns + x];
        }

        void OnEnable() => Connect();
        void Start() => Connect();

        [ContextMenu("Reconnect Terrains")]
        public void Connect()
        {
            if (tiles == null || columns < 1 || rows < 1 || tiles.Length != columns * rows) return;
            for (int row = 0; row < rows; row++)
            for (int x = 0; x < columns; x++)
            {
                Terrain tile = At(x, row);
                if (!tile) continue;
                tile.allowAutoConnect = false;
                tile.SetNeighbors(
                    x == 0 && west ? west.At(west.columns-1,row) : At(x-1,row),
                    row == 0 && north ? north.At(x,north.rows-1) : At(x,row-1),
                    x == columns-1 && east ? east.At(0,row) : At(x+1,row),
                    row == rows-1 && south ? south.At(x,0) : At(x,row+1));
            }
        }
    }
}
