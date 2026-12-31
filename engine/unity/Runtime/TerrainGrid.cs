using UnityEngine;

namespace YmirLand
{
    [ExecuteAlways, DisallowMultipleComponent]
    public sealed class TerrainGrid : MonoBehaviour
    {
        public Terrain[] tiles;   // some are missing while only a part of a split world is open for editing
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

        /// <summary>Samples along a side of a full tile. Tiles of open sea may have fewer.</summary>
        public int Samples
        {
            get
            {
                int most = 0;
                foreach (Terrain tile in tiles) if (tile && tile.terrainData) most = Mathf.Max(most, tile.terrainData.heightmapResolution);
                return most;
            }
        }

        // Unity draws neighbours as one surface only when they have the same samples.
        static Terrain Alike(Terrain tile, Terrain other) =>
            other && other.terrainData && tile.terrainData && other.terrainData.heightmapResolution == tile.terrainData.heightmapResolution ? other : null;

        void OnEnable() => Connect();
        void Start() => Connect();

        /// <summary>Tells the Ymir/Terrain material where the grid is, for the picture it shows far away.</summary>
        public void PlacePicture()
        {
            var first = tiles != null ? System.Array.Find(tiles, t => t) : null;
            if (!first || !first.terrainData || !first.materialTemplate || !first.materialTemplate.HasProperty("_PictureArea")) return;
            var size = first.terrainData.size;
            var area = new Vector4(transform.position.x, transform.position.z, 1 / (size.x * columns), 1 / (size.z * rows));
            if (first.materialTemplate.GetVector("_PictureArea") != area) first.materialTemplate.SetVector("_PictureArea", area);
        }

        [ContextMenu("Reconnect Terrains")]
        public void Connect()
        {
            if (tiles == null || columns < 1 || rows < 1 || tiles.Length != columns * rows) return;
            PlacePicture();
            for (int row = 0; row < rows; row++)
            for (int x = 0; x < columns; x++)
            {
                Terrain tile = At(x, row);
                if (!tile) continue;
                tile.allowAutoConnect = false;
                tile.SetNeighbors(
                    Alike(tile, x == 0 && west ? west.At(west.columns-1,row) : At(x-1,row)),
                    Alike(tile, row == 0 && north ? north.At(x,north.rows-1) : At(x,row-1)),
                    Alike(tile, x == columns-1 && east ? east.At(0,row) : At(x+1,row)),
                    Alike(tile, row == rows-1 && south ? south.At(x,0) : At(x,row+1)));
            }
        }
    }
}
