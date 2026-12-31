using System;
using System.IO;
using System.Threading.Tasks;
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
            public string rowOrder, encoding, frameId, picture;
            public string[] sea;   // tiles of open sea, as "column_row": they have fewer samples
            public int seaResolution, seaColorResolution;

            public bool Packed => version > 1;
            public string Heights => Packed ? ".r16z" : ".r16";
            public string Picture => version > 1 && picture == "jpg" ? ".jpg" : ".png";
            public bool Sea(string id) => sea != null && Array.IndexOf(sea, id) >= 0;
            public int Samples(string id) => Sea(id) ? seaResolution : resolution;
            public int Colours(string id) => Sea(id) ? seaColorResolution : colorResolution > 0 ? colorResolution : resolution;
        }

        [MenuItem("Tools/YmirLand/Import Terrain Grid...")]
        static void Choose()
        {
            string path = EditorUtility.OpenFilePanel("Select unity/terrain.json", "", "json");
            if (string.IsNullOrEmpty(path)) return;
            try
            {
                var spec = JsonUtility.FromJson<GridSpec>(File.ReadAllText(path));
                if (!ImportJob.Agreed($"Import {spec.columns} x {spec.rows} tiles of {spec.resolution} samples?", Stages(spec))) return;
                TerrainGrid grid = Import(path);
                Undo.RegisterCreatedObjectUndo(grid.gameObject, "Import YmirLand terrain");
                Selection.activeGameObject = grid.gameObject;
                if (SceneView.lastActiveSceneView) SceneView.lastActiveSceneView.FrameSelected();
            }
            catch (OperationCanceledException) { }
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
            if (s == null || s.version < 1 || s.version > 2 || s.columns < 1 || s.columns > 16 || s.rows < 1 || s.rows > 16 ||
                s.rowOrder != "north-to-south" || s.encoding != (s.Packed ? "uint16-differences-deflate" : "uint16-le") ||
                s.resolution < 33 || s.resolution > 4097 || !Mathf.IsPowerOfTwo(s.resolution - 1) ||
                !Valid(s.tileSize) || s.tileSize <= 0 || !Valid(s.height) || s.height <= 0 ||
                !Valid(s.originX) || !Valid(s.originZ) || !Valid(s.baseY) ||
                s.colorResolution != 0 && (s.colorResolution < 2 || s.colorResolution > 4097))
                throw new InvalidDataException(s != null && s.version > 2 ? "This export needs a newer version of the YmirLand package. It comes with one, in its Package folder." : "Invalid YmirLand terrain.json");
            if (s.sea != null && s.sea.Length > 0 && (s.seaResolution < 33 || s.seaResolution > s.resolution || (s.resolution - 1) % (s.seaResolution - 1) != 0 || s.seaColorResolution < 2 || s.seaColorResolution > 4097))
                throw new InvalidDataException("Invalid sea tiles in terrain.json");
            // Every border, at the samples both sides have. A few tiles are read side by side.
            var souths = new ushort[s.columns][];
            for (int row = 0; row < s.rows; row++)
            {
                var norths = new ushort[s.columns][]; var wests = new ushort[s.columns][]; var easts = new ushort[s.columns][]; var ends = new ushort[s.columns][];
                int line = row;
                try
                {
                    Parallel.For(0, s.columns, new ParallelOptions { MaxDegreeOfParallelism = 4 }, x =>
                    {
                        string id = $"{x}_{line}", prefix = Path.Combine(folder, id);
                        if (!File.Exists(prefix + s.Heights) || !File.Exists(prefix + s.Picture))
                            throw new InvalidDataException($"Missing texture or heights for tile {x}, {line}");
                        int n = s.Samples(id);
                        var codes = TileSamples.Open(prefix + s.Heights, n, s.Packed);
                        ushort[] Take(int first, int step) { var part = new ushort[n]; for (int k = 0; k < n; k++) part[k] = codes[first + k * step]; return part; }
                        norths[x] = Take(0, 1); ends[x] = Take((n - 1) * n, 1); wests[x] = Take(0, n); easts[x] = Take(n - 1, n);
                    });
                }
                catch (AggregateException e) { throw e.InnerException is InvalidDataException ? e.InnerException : e; }
                for (int x = 0; x < s.columns; x++)
                    if (row > 0 && !Meet(souths[x], norths[x]) || x > 0 && !Meet(easts[x - 1], wests[x]))
                        throw new InvalidDataException($"Mismatched height border at {x}, {row}");
                souths = ends;
            }
        }

        static bool Meet(ushort[] one, ushort[] two)
        {
            int few = Mathf.Min(one.Length, two.Length) - 1, a = (one.Length - 1) / few, b = (two.Length - 1) / few;
            for (int k = 0; k <= few; k++) if (one[k * a] != two[k * b]) return false;
            return true;
        }

        /// <summary>What a terrain.json says about itself, without opening its tiles.</summary>
        internal static WorldSummary Look(string path)
        {
            GridSpec s = null;
            try { s = JsonUtility.FromJson<GridSpec>(File.ReadAllText(path)); }
            catch (ArgumentException) { }
            if (s == null || s.columns < 1 || s.rows < 1 || s.tileSize <= 0) throw new InvalidDataException("Invalid YmirLand terrain.json");
            return new WorldSummary { terrain = path, city = "", frameId = s.frameId, columns = s.columns, rows = s.rows, resolution = s.resolution, tileSize = s.tileSize };
        }

        internal static ImportJob.Stage[] StagesOf(string path) => Stages(JsonUtility.FromJson<GridSpec>(File.ReadAllText(path)));

        static ImportJob.Stage[] Stages(GridSpec spec)
        {
            // A tile has a fixed cost and one that grows with its samples.
            double side = spec.colorResolution > 0 ? spec.colorResolution : spec.resolution, tiles = (double)spec.columns * spec.rows;
            if (spec.sea != null) tiles -= spec.sea.Length * .9;
            return new[] {
                new ImportJob.Stage("Pictures", "pictures", tiles * (1 + side * side * .4e-6), .05),
                new ImportJob.Stage("Heights", "heights", tiles * (1 + (double)spec.resolution * spec.resolution * .4e-6), .2)
            };
        }

        const int Group = 16;   // tiles that Unity imports together. The bar moves and Cancel works between groups.

        /// <summary>Work on many assets that Unity imports together at the end, instead of one by one.</summary>
        static void Batch(Action work)
        {
            AssetDatabase.StartAssetEditing();
            try { work(); }
            finally { AssetDatabase.StopAssetEditing(); }
        }

        /// <summary>The pictures of the tiles as compressed textures with mip levels. They have no alpha: terrain shaders
        /// read smoothness from there, and an opaque picture would make the ground a mirror.</summary>
        static void Colours(string[] sources, string[] paths)
        {
            // The settings go in while the files are tiny blanks, so each real picture is compressed once.
            var small = new Texture2D(4, 4, TextureFormat.RGB24, false);
            byte[] blank = paths.Length > 0 && paths[0].EndsWith(".jpg") ? small.EncodeToJPG() : small.EncodeToPNG();
            UnityEngine.Object.DestroyImmediate(small);
            Batch(() => {
                foreach (string path in paths)
                {
                    File.WriteAllBytes(path, blank);
                    AssetDatabase.ImportAsset(path);
                }
            });
            for (int first = 0; first < paths.Length; first += Group)
            {
                ImportJob.Tell("pictures", (first + 1.0) / (paths.Length + 1));
                int last = Mathf.Min(paths.Length, first + Group);
                Batch(() => {
                for (int i = first; i < last; i++)
                {
                    var importer = (TextureImporter)AssetImporter.GetAtPath(paths[i]);
                    importer.alphaSource = TextureImporterAlphaSource.None;
                    importer.npotScale = TextureImporterNPOTScale.None;
                    importer.wrapMode = TextureWrapMode.Clamp;
                    importer.filterMode = FilterMode.Trilinear;
                    importer.anisoLevel = 4;
                    importer.maxTextureSize = 8192;
                    importer.mipmapEnabled = true;
                    importer.streamingMipmaps = true;
                    File.Copy(sources[i], paths[i], true);
                    importer.SaveAndReimport();
                }
                });
            }
        }

        /// <summary>Rounds the size and the corner of the grid to steps that a float holds everywhere on it. Without this the
        /// borders of two neighbours differ by a millimetre or two, and the sky shows through as dots.</summary>
        static void Snap(GridSpec s)
        {
            if (s.worldMode) return;   // grids of a world meet each other at the numbers of the file
            int most = Mathf.Max(s.columns, s.rows);
            double side = (double)s.tileSize * most, far = side;
            foreach (double corner in new double[] { s.originX, s.originZ }) far = Math.Max(far, Math.Max(Math.Abs(corner), Math.Abs(corner + side)));
            double step = Math.Pow(2, Math.Floor(Math.Log(far, 2)) - 23);
            float Round(float v) => (float)(Math.Round(v / step) * step);
            float size = Round(s.tileSize);
            if (Math.Abs((double)size - s.tileSize) * most > Math.Max(.05, side * 1e-6)) return;   // the roads and buildings keep their own metres
            s.tileSize = size; s.originX = Round(s.originX); s.originZ = Round(s.originZ);
        }

        public static TerrainGrid Import(string path)
        {
            var spec = JsonUtility.FromJson<GridSpec>(File.ReadAllText(path));
            string folder = Path.Combine(Path.GetDirectoryName(path), "tiles");
            Check(spec, folder);
            Snap(spec);
            string output = Places.NewFolder("Terrain");
            var root = new GameObject("YmirLand " + Path.GetFileName(output));
            using var job = new ImportJob("terrain", Stages(spec));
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
                var ids = new string[grid.tiles.Length];
                for (int i = 0; i < ids.Length; i++) ids[i] = $"{i % grid.columns}_{i / grid.columns}";
                job.Begin("pictures");
                Colours(Array.ConvertAll(ids, i => Path.Combine(folder, i + spec.Picture)),
                    Array.ConvertAll(ids, i => $"{output}/Color_{i}{spec.Picture}"));
                job.Begin("heights");
                void Tile(int index)
                {
                    int row = index / grid.columns, x = index % grid.columns;
                    string id = ids[index];
                    job.Step((double)index / grid.tiles.Length);
                    string source = Path.Combine(folder, id);
                    int n = spec.Samples(id);
                    var codes = TileSamples.Open(source + spec.Heights, n, spec.Packed);
                    var values = new float[n, n];
                    for (int y = 0; y < n; y++)
                    for (int u = 0; u < n; u++) values[n - 1 - y, u] = codes[y * n + u] / 65535f;
                    int m = spec.Colours(id);
                    var texture = AssetDatabase.LoadAssetAtPath<Texture2D>($"{output}/Color_{id}{spec.Picture}");
                    if (!texture || texture.width != m || texture.height != m) throw new InvalidDataException($"Invalid texture {id}");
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
                for (int first = 0; first < grid.tiles.Length; first += Group)
                {
                    int from = first;
                    Batch(() => { for (int i = from; i < Mathf.Min(grid.tiles.Length, from + Group); i++) Tile(i); });
                }
                LandMap.Import(path, output, grid.columns, grid.rows);
                grid.Connect();
                foreach (Terrain terrain in grid.tiles) AssetDatabase.SaveAssetIfDirty(terrain.terrainData);
                UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(root.scene);
                job.Finish();
                return grid;
            }
            catch
            {
                UnityEngine.Object.DestroyImmediate(root);
                AssetDatabase.DeleteAsset(output);
                throw;
            }
        }
    }
}
