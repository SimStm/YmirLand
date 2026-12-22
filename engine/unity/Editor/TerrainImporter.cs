using System;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    public static class TerrainImporter
    {
        [Serializable]
        sealed class GridSpec
        {
            public int version, columns, rows, resolution, colorResolution;
            public bool worldMode, fullCell;
            public int cellX, cellSouth, cellWidth;
            public float tileSize, originX, originZ, baseY, height;
            public string rowOrder, encoding, frameId;
        }

        [MenuItem("Tools/YmirLand/Import Terrain Grid...")]
        static void Choose()
        {
            string path = EditorUtility.OpenFilePanel("Select unity/terrain.json", "", "json");
            if (string.IsNullOrEmpty(path)) return;
            try
            {
                TerrainGrid grid = Import(path);
                Undo.RegisterCreatedObjectUndo(grid.gameObject, "Import YmirLand terrain");
                Selection.activeGameObject = grid.gameObject;
                if (SceneView.lastActiveSceneView) SceneView.lastActiveSceneView.FrameSelected();
            }
            catch (Exception e)
            {
                EditorUtility.DisplayDialog("YmirLand", e.Message, "OK");
                Debug.LogException(e);
            }
        }

        [MenuItem("Tools/YmirLand/Join Selected World Cells")]
        static void SelectedCells()
        {
            try
            {
                var grids = Array.ConvertAll(Selection.gameObjects, o => o.GetComponent<TerrainGrid>());
                Join(grids, Selection.activeGameObject ? Selection.activeGameObject.GetComponent<TerrainGrid>() : null);
            }
            catch (Exception e) { EditorUtility.DisplayDialog("YmirLand", e.Message, "OK"); }
        }

        static void CheckSeam(TerrainGrid a, TerrainGrid b, bool horizontal)
        {
            if (!b) return;
            int count = horizontal ? a.rows : a.columns;
            for (int j=0; j<count; j++)
            {
                var first = (horizontal ? a.At(a.columns-1,j) : a.At(j,a.rows-1)).terrainData;
                var second = (horizontal ? b.At(0,j) : b.At(j,0)).terrainData;
                int n = first.heightmapResolution;
                if (n != second.heightmapResolution || first.size != second.size)
                    throw new InvalidDataException("Terrain sizes or sample counts differ.");
                for (int k=0; k<n; k++)
                {
                    float left = horizontal ? first.GetHeight(n-1,k) : first.GetHeight(k,0);
                    float right = horizontal ? second.GetHeight(0,k) : second.GetHeight(k,n-1);
                    if (left != right) throw new InvalidDataException("World edges differ. Check source and seed.");
                }
            }
        }

        public static void Join(TerrainGrid[] grids, TerrainGrid anchor)
        {
            if (!anchor || grids.Length<2 || Array.IndexOf(grids,anchor)<0)
                throw new InvalidDataException("Select two or more world grid roots.");
            var cells = new System.Collections.Generic.Dictionary<Vector2Int,TerrainGrid>();
            foreach (var grid in grids)
            {
                if (!grid || !grid.worldMode || !grid.fullCell || grid.cellWidth<=0 ||
                    grid.cellWidth!=anchor.cellWidth || grid.rows!=anchor.rows || grid.columns!=anchor.columns ||
                    grid.gameObject.scene!=anchor.gameObject.scene || grid.transform.parent ||
                    grid.transform.rotation!=Quaternion.identity || grid.transform.localScale!=Vector3.one ||
                    grid.transform.position.y!=anchor.transform.position.y)
                    throw new InvalidDataException("Use matching full cells with default rotation, scale and elevation.");
                foreach (var other in new[]{grid.north,grid.east,grid.south,grid.west})
                    if (other && Array.IndexOf(grids,other)<0)
                        throw new InvalidDataException("Include all previously linked cells.");
                var key = new Vector2Int(grid.cellX,grid.cellSouth);
                if (cells.ContainsKey(key)) throw new InvalidDataException("Duplicate cell coordinates.");
                cells.Add(key,grid);
            }
            TerrainGrid Neighbor(TerrainGrid g,int x,int z) =>
                cells.TryGetValue(new Vector2Int(g.cellX+x,g.cellSouth+z),out var adjacent) ? adjacent : null;
            var reached = new System.Collections.Generic.HashSet<TerrainGrid>{anchor};
            var queue = new System.Collections.Generic.Queue<TerrainGrid>();
            queue.Enqueue(anchor);
            while (queue.Count>0)
            {
                var g=queue.Dequeue();
                CheckSeam(g,Neighbor(g,1,0),true);
                CheckSeam(g,Neighbor(g,0,1),false);
                foreach (var neighbor in new[]{Neighbor(g,-1,0),Neighbor(g,1,0),Neighbor(g,0,-1),Neighbor(g,0,1)})
                    if (neighbor && reached.Add(neighbor)) queue.Enqueue(neighbor);
            }
            if (reached.Count!=grids.Length) throw new InvalidDataException("The cells must form one connected region.");
            foreach (var grid in grids)
            {
                Undo.RecordObjects(new UnityEngine.Object[]{grid,grid.transform}, "Join YmirLand cells");
                Undo.RecordObjects(grid.tiles,"Join YmirLand cells");
                grid.transform.position=anchor.transform.position+grid.RelativeOffset(anchor);
                grid.west=Neighbor(grid,-1,0);
                grid.east=Neighbor(grid,1,0);
                grid.north=Neighbor(grid,0,-1);
                grid.south=Neighbor(grid,0,1);
                grid.Connect();
                EditorUtility.SetDirty(grid);
            }
        }

        static bool Valid(float value) => !float.IsNaN(value) && !float.IsInfinity(value);

        static void Check(GridSpec s, string folder)
        {
            if (s == null || s.version != 1 || s.columns < 1 || s.columns > 16 || s.rows < 1 || s.rows > 16 ||
                s.rowOrder != "north-to-south" || s.encoding != "uint16-le" ||
                s.resolution < 33 || s.resolution > 2049 || !Mathf.IsPowerOfTwo(s.resolution - 1) ||
                !Valid(s.tileSize) || s.tileSize <= 0 || !Valid(s.height) || s.height <= 0 ||
                !Valid(s.originX) || !Valid(s.originZ) || !Valid(s.baseY) ||
                s.colorResolution != 0 && (s.colorResolution < 2 || s.colorResolution > 4097))
                throw new InvalidDataException("Invalid YmirLand terrain.json");
            int n = s.resolution;
            var above = new byte[s.columns][];
            for (int row = 0; row < s.rows; row++)
            {
                byte[] left = null;
                for (int x = 0; x < s.columns; x++)
                {
                    string prefix = Path.Combine(folder, $"{x}_{row}");
                    if (new FileInfo(prefix + ".r16").Length != n * n * 2 || !File.Exists(prefix + ".png"))
                        throw new InvalidDataException($"Missing texture or invalid data for tile {x}, {row}");
                    byte[] data = File.ReadAllBytes(prefix + ".r16");
                    for (int i = 0; i < n * 2; i++)
                    {
                        int offset = (i / 2) * n * 2 + i % 2;
                        if ((row > 0 && above[x][i] != data[i]) ||
                            (x > 0 && left[offset + 2 * (n - 1)] != data[offset]))
                            throw new InvalidDataException($"Mismatched height border at {x}, {row}");
                    }
                    left = data;
                    above[x] = new byte[n * 2];
                    Array.Copy(data, data.Length - n * 2, above[x], 0, n * 2);
                }
            }
        }

        public static TerrainGrid Import(string path)
        {
            var spec = JsonUtility.FromJson<GridSpec>(File.ReadAllText(path));
            string folder = Path.Combine(Path.GetDirectoryName(path), "tiles");
            Check(spec, folder);
            string output = AssetDatabase.GenerateUniqueAssetPath("Assets/YmirLand Terrain");
            string guid = AssetDatabase.CreateFolder("Assets", Path.GetFileName(output));
            if (string.IsNullOrEmpty(guid)) throw new IOException("Could not create terrain asset folder");
            output = AssetDatabase.GUIDToAssetPath(guid);
            var root = new GameObject(Path.GetFileName(output));
            try
            {
                root.transform.position = new Vector3(spec.originX, spec.baseY, spec.originZ);
                var grid = root.AddComponent<TerrainGrid>();
                grid.frameId = spec.frameId;
                grid.worldMode = spec.worldMode;
                grid.fullCell = spec.fullCell;
                grid.cellX = spec.cellX;
                grid.cellSouth = spec.cellSouth;
                grid.cellWidth = spec.cellWidth;
                grid.columns = spec.columns;
                grid.rows = spec.rows;
                grid.tiles = new Terrain[grid.rows * grid.columns];
                int n = spec.resolution;
                for (int row = 0; row < grid.rows; row++)
                for (int x = 0; x < grid.columns; x++)
                {
                    int index = row * grid.columns + x;
                    string id = $"{x}_{row}";
                    if (!Application.isBatchMode && EditorUtility.DisplayCancelableProgressBar(
                        "YmirLand", $"Terrain {id}", (float)index / grid.tiles.Length))
                        throw new OperationCanceledException("Import cancelled");
                    string source = Path.Combine(folder, id);
                    byte[] bytes = File.ReadAllBytes(source + ".r16");
                    var values = new float[n, n];
                    for (int y = 0; y < n; y++)
                    for (int u = 0; u < n; u++)
                    {
                        int i = (y * n + u) * 2;
                        values[n - 1 - y, u] = (bytes[i] | bytes[i + 1] << 8) / 65535f;
                    }
                    var texture = new Texture2D(2, 2, TextureFormat.RGBA32, false);
                    int m = spec.colorResolution > 0 ? spec.colorResolution : n;
                    if (!texture.LoadImage(File.ReadAllBytes(source + ".png")) || texture.width != m || texture.height != m)
                    {
                        UnityEngine.Object.DestroyImmediate(texture);
                        throw new InvalidDataException($"Invalid texture {id}");
                    }
                    // Terrain shaders read smoothness from the diffuse alpha: an opaque PNG would make the ground a mirror.
                    var pixels = texture.GetPixels32();
                    for (int k = 0; k < pixels.Length; k++) pixels[k].a = 0;
                    texture.SetPixels32(pixels);
                    texture.Apply(false);
                    texture.wrapMode = TextureWrapMode.Clamp;
                    texture.filterMode = FilterMode.Bilinear;
                    AssetDatabase.CreateAsset(texture, $"{output}/Color_{id}.asset");
                    float cell = spec.tileSize / (m - 1); // colour texels sit on their own grid, shared at tile edges
                    var layer = new TerrainLayer {
                        diffuseTexture = texture, smoothness = 0,
                        tileSize = Vector2.one * (spec.tileSize + cell),
                        tileOffset = Vector2.one * (cell * .5f)
                    };
                    AssetDatabase.CreateAsset(layer, $"{output}/Layer_{id}.terrainlayer");
                    var data = new TerrainData {
                        heightmapResolution = n, alphamapResolution = 32,
                        size = new Vector3(spec.tileSize, spec.height, spec.tileSize)
                    };
                    // Unity serializes alphamap subassets only after TerrainData has an asset path.
                    AssetDatabase.CreateAsset(data, $"{output}/Terrain_{id}.asset");
                    data.terrainLayers = new[] { layer };
                    data.SetHeights(0, 0, values);
                    var coverage = new float[32, 32, 1];
                    for (int v = 0; v < 32; v++)
                    for (int u = 0; u < 32; u++) coverage[v, u, 0] = 1;
                    data.SetAlphamaps(0, 0, coverage);
                    EditorUtility.SetDirty(data);
                    var tile = Terrain.CreateTerrainGameObject(data);
                    tile.name = $"Terrain_{id}";
                    tile.transform.SetParent(root.transform, false);
                    tile.transform.localPosition = new Vector3(x * spec.tileSize, 0, (grid.rows - 1 - row) * spec.tileSize);
                    grid.tiles[index] = tile.GetComponent<Terrain>();
                }
                grid.Connect();
                foreach (Terrain terrain in grid.tiles) AssetDatabase.SaveAssetIfDirty(terrain.terrainData);
                UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(root.scene);
                return grid;
            }
            catch
            {
                UnityEngine.Object.DestroyImmediate(root);
                AssetDatabase.DeleteAsset(output);
                throw;
            }
            finally
            {
                if (!Application.isBatchMode) EditorUtility.ClearProgressBar();
            }
        }
    }
}
