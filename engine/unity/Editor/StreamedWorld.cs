using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace YmirLand.Editor
{
    /// <summary>Whether the tiles of a world still match what they were made from.</summary>
    public enum TilesAre { Current, Older, Unknown }

    /// <summary>The way to and fro of a world that was split into tiles: open it to edit, whole or some tiles of it, update the
    /// tiles, and tell which of the two is newer. How the world is kept for editing is known only here: each tile has a scene
    /// with its ground and what stands on it, Edit_x_y, and Edit holds the empty grid with its folders. While the world is
    /// edited, the open tiles are together in Source, which counts until it is put away again. A world whose things hold on
    /// to each other across tiles, as one road network does, stays in Source all the time.</summary>
    public static class StreamedWorld
    {
        const string Edited="/Source.unity", Frame="/Edit.unity", Kept="/World.asset", Before="/Source before tiles.unity";
        /// <summary>Why a world stays in one scene.</summary>
        internal const string Network="network", Links="links", Ground="ground";

        internal static string EditPath(string folder) => folder+Edited;
        internal static string FramePath(string folder) => folder+Frame;
        internal static string TilePath(string folder,int columns,int i) => $"{folder}/Edit_{i%columns}_{i/columns}.unity";

        /// <summary>Whether each tile of a world has its own scene to edit.</summary>
        internal static bool ByTile(string folder) => File.Exists(FramePath(folder));
        static bool Working(string folder) => File.Exists(EditPath(folder));

        /// <summary>The folder of the world that a scene holds for editing, or null for any other scene.</summary>
        internal static string FolderOf(Scene scene) => Path.GetFileName(scene.path)==Edited.Substring(1) ? Path.GetDirectoryName(scene.path).Replace('\\','/') : null;

        internal static TerrainStreamer In(string folder) => folder==null ? null :
            Object.FindObjectsByType<TerrainStreamer>(FindObjectsInactive.Include,FindObjectsSortMode.None).FirstOrDefault(w=>w.folder==folder);

        /// <summary>What is kept about a world. Null for one that an older version split.</summary>
        public static WorldFile FileOf(string folder) => AssetDatabase.LoadAssetAtPath<WorldFile>(folder+Kept);

        /// <summary>The world that a grid is the editable side of. Null for a grid that was not split, or while the scene of its world is closed.</summary>
        public static TerrainStreamer Of(TerrainGrid grid) => grid ? In(FolderOf(grid.gameObject.scene)) : null;

        /// <summary>Whether a grid belongs to a world that was split, also while the scene of that world is closed.</summary>
        public static bool IsPart(TerrainGrid grid) => grid && FolderOf(grid.gameObject.scene) is string folder && Directory.EnumerateFiles(folder,"Tile_*.unity").Any();

        public static bool CanEdit(TerrainStreamer world) => world && !string.IsNullOrEmpty(world.folder) && (Working(world.folder) || ByTile(world.folder));

        /// <summary>The grid of a world while it is open for editing, else null. Tiles that are not open are missing in it.</summary>
        public static TerrainGrid Open(TerrainStreamer world)
        {
            if(!world || string.IsNullOrEmpty(world.folder)) return null;
            var scene=SceneManager.GetSceneByPath(EditPath(world.folder));
            return scene.IsValid() && scene.isLoaded ? GridIn(scene) : null;
        }

        /// <summary>The tiles that are being edited, open now or put aside without an update. Empty when the world is not being edited.</summary>
        public static int[] Editing(TerrainStreamer world)
        {
            if(!world || !Working(world.folder) || !ByTile(world.folder)) return Open(world)?All(world):Array.Empty<int>();
            var file=FileOf(world.folder);
            return file && file.open.Count>0?file.open.ToArray():All(world);
        }

        static int[] All(TerrainStreamer world) => Enumerable.Range(0,world.tiles.Length).ToArray();

        static TerrainGrid GridIn(Scene scene) => scene.GetRootGameObjects().Select(o=>o.GetComponent<TerrainGrid>()).FirstOrDefault(g=>g);

        // ---- which tiles open together

        /// <summary>What opens with some chosen tiles. The roads of a part shape every tile under them, so all those tiles open with the part.</summary>
        public sealed class Area { public int[] tiles; public string[] parts; }

        static readonly Dictionary<string,(string hash,HashSet<string> files)> shaped=new Dictionary<string,(string,HashSet<string>)>();

        /// <summary>Files that a scene and all it uses are made of. Reading them takes a moment, so they are remembered until the scene changes.</summary>
        static HashSet<string> Files(string scene)
        {
            string hash=Hash(scene);
            if(!shaped.TryGetValue(scene,out var known) || known.hash!=hash) shaped[scene]=known=(hash,new HashSet<string>(AssetDatabase.GetDependencies(scene,true)));
            return known.files;
        }

        public static Area Reach(TerrainStreamer world,IEnumerable<int> chosen)
        {
            var asked=new HashSet<int>(chosen); var all=new SortedSet<int>(asked); var parts=new List<string>(); var file=FileOf(world.folder);
            if(file && file.ground.Length==world.tiles.Length)
            {
                var ground=file.ground.Select(AssetDatabase.GUIDToAssetPath).ToArray();
                foreach(string part in CityImporter.ArcadeParts(world.gameObject.scene))
                {
                    var files=Files(part); var under=Enumerable.Range(0,ground.Length).Where(i=>ground[i]!="" && files.Contains(ground[i])).ToArray();
                    if(!under.Any(asked.Contains)) continue;
                    parts.Add(part); all.UnionWith(under);
                }
            }
            return new Area { tiles=all.ToArray(), parts=parts.ToArray() };
        }

        /// <summary>Why the tiles of a world cannot be opened one by one, or null when they can.</summary>
        public static string OnlyWhole(TerrainStreamer world)
        {
            var file=FileOf(world.folder);
            return !file || file.whole=="" ? null :
                file.whole==Network?"The roads are one network of Arcade Road Builder, which opens only as a whole. Choose Edit Whole World. To edit some tiles at a time, import the roads in parts.":
                file.whole==Links?"Some objects of this world point to objects on other tiles, and that only holds while everything is together. Choose Edit Whole World.":
                "The terrain data of this world is not saved in files of its own. Choose Edit Whole World.";
        }

        // ---- open

        /// <summary>Opens the world for editing beside the scene of its tiles: all of it, or only some tiles and what opens with
        /// them. Their light meshes are hidden meanwhile. Changes of an earlier edit are kept.</summary>
        public static TerrainGrid Edit(TerrainStreamer world,IEnumerable<int> chosen=null)
        {
            if(Application.isPlaying) throw new InvalidDataException("Leave Play mode first.");
            if(!CanEdit(world)) throw new InvalidDataException("The scene with the editable world is missing: "+(world?EditPath(world.folder):"no world is selected."));
            string folder=world.folder; var grid=Open(world); Area area=null;
            Found(world);
            if(chosen!=null)
            {
                if(!chosen.Any()) throw new InvalidDataException("Choose at least one tile.");
                if(OnlyWhole(world) is string why) throw new InvalidDataException(why);
                if(!ByTile(folder)) { Apart(world); grid=null; }
                area=Reach(world,chosen); if(area.tiles.Length==world.tiles.Length) area.tiles=null;
            }
            if(ByTile(folder) && Working(folder) && !Editing(world).SequenceEqual(area?.tiles??All(world)))
            {   // Other tiles are being edited: they go back to their scenes first, with their changes.
                if(!Close(world)) throw new OperationCanceledException();
                if(Working(folder)) PutAway(world);
                grid=null;
            }
            if(!grid) grid=Working(folder)?GridIn(EditorSceneManager.OpenScene(EditPath(folder),OpenSceneMode.Additive)):Together(world,area?.tiles);
            if(!grid) throw new InvalidDataException("There is no terrain grid in "+EditPath(folder)+".");
            if(area!=null) foreach(string part in area.parts) if(!SceneManager.GetSceneByPath(part).isLoaded) EditorSceneManager.OpenScene(part,OpenSceneMode.Additive);
            foreach(int i in Editing(world)) if(world.tiles[i].far) SceneVisibilityManager.instance.Hide(world.tiles[i].far.gameObject,true);
            return grid;
        }

        /// <summary>A world that is in one scene gets a scene for each tile. The scene it was in stays as a copy.</summary>
        static void Apart(TerrainStreamer world)
        {
            string folder=world.folder; var grid=Open(world);
            if(grid && Unsaved(world) && !Close(world)) throw new OperationCanceledException();
            string copy=Copied(folder);
            try { PutAway(world); } catch { AssetDatabase.DeleteAsset(copy); throw; }
        }

        internal static string Copied(string folder)
        {
            string copy=AssetDatabase.GenerateUniqueAssetPath(folder+Before);
            if(!AssetDatabase.CopyAsset(EditPath(folder),copy)) throw new IOException("Could not copy "+EditPath(folder));
            return copy;
        }

        /// <summary>Brings tiles together in one scene to edit. Null brings all of them.</summary>
        static TerrainGrid Together(TerrainStreamer world,int[] tiles)
        {
            string folder=world.folder; var file=FileOf(folder); Scene all=default, one=default; bool done=false;
            using var job=new ImportJob("the world",new ImportJob.Stage("Opening tiles","open",(tiles??All(world)).Length,.1));
            try
            {
                job.Begin("open");
                all=EditorSceneManager.OpenScene(FramePath(folder),OpenSceneMode.Additive); var grid=GridIn(all);
                if(!grid) throw new InvalidDataException("There is no terrain grid in "+FramePath(folder)+".");
                int count=0; tiles=tiles??All(world);
                foreach(int i in tiles)
                {
                    job.Step((double)count++/tiles.Length);
                    one=EditorSceneManager.OpenScene(TilePath(folder,world.columns,i),OpenSceneMode.Additive);
                    WorldItems.Join(grid,i,one.GetRootGameObjects().Single());
                    EditorSceneManager.CloseScene(one,true);
                }
                foreach(var solid in grid.GetComponentsInChildren<CityColliders>(true)) WorldItems.Solid(solid);
                grid.Connect();
                file.open=tiles.Length==world.tiles.Length?new List<int>():tiles.ToList();
                if(!EditorSceneManager.SaveScene(all,EditPath(folder))) throw new IOException("Could not save "+EditPath(folder));
                file.opened=Hash(EditPath(folder)); Save(file);
                job.Finish(); done=true;
                return grid;
            }
            finally
            {
                if(!done)
                {
                    if(one.IsValid() && one.isLoaded) EditorSceneManager.CloseScene(one,true);
                    if(all.IsValid() && all.isLoaded) EditorSceneManager.CloseScene(all,true);
                    AssetDatabase.DeleteAsset(EditPath(folder));
                }
            }
        }

        // ---- put away

        /// <summary>The scenes of the open tiles, saved, or null with the reason when some things point across tiles.</summary>
        internal static GameObject[] Store(TerrainGrid grid,string folder,WorldFile file,List<Scene> opened,out string across)
        {
            var folders=new List<string>(); int columns=grid.columns; across=null;
            var roots=WorldItems.Sort(grid,file.folders,folders);
            foreach(var root in roots.Where(r=>r))
            {
                int i=Array.IndexOf(roots,root); ImportJob.Tell("split",.3*i/roots.Length);
                var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Additive); opened.Add(scene);
                SceneManager.MoveGameObjectToScene(root,scene);
                if(!EditorSceneManager.SaveScene(scene,TilePath(folder,columns,i))) throw new IOException("Could not save "+TilePath(folder,columns,i));
            }
            foreach(var root in roots.Where(r=>r)) if(EditorSceneManager.DetectCrossSceneReferences(root.scene)) { across=Pointing(root); break; }
            file.folders=folders; Save(file);
            return roots;
        }

        /// <summary>The first object under a root that points out of its scene.</summary>
        static string Pointing(GameObject root)
        {
            foreach(var part in root.GetComponentsInChildren<Component>(true))
            {
                if(!part) continue;
                var item=new SerializedObject(part).GetIterator();
                while(item.Next(true))
                {
                    if(item.propertyType!=SerializedPropertyType.ObjectReference) continue;
                    var to=item.objectReferenceValue; var other=to is Component c?c.gameObject:to as GameObject;
                    if(other && other.scene.IsValid() && other.scene!=root.scene) return $"\"{part.name}\" points to \"{other.name}\"";
                }
            }
            return $"something on {root.name} points to another tile";
        }

        /// <summary>Saves the empty grid with its folders, once its tiles are stored, and lets go of the scene they were together in.</summary>
        internal static void Stored(Scene all,string folder,WorldFile file)
        {
            if(!EditorSceneManager.SaveScene(all,FramePath(folder),true)) throw new IOException("Could not save "+FramePath(folder));
            file.whole=""; Save(file);
            Dropped(all,folder,file);
        }

        static void Dropped(Scene all,string folder,WorldFile file)
        {
            if(all.IsValid() && all.isLoaded) EditorSceneManager.CloseScene(all,true);
            AssetDatabase.DeleteAsset(EditPath(folder));
            file.open.Clear(); file.opened=""; Save(file);
        }

        /// <summary>Takes the tiles that were together back to their own scenes, without making the tiles of the game again.</summary>
        static void PutAway(TerrainStreamer world)
        {
            string folder=world.folder; var file=FileOf(folder)?FileOf(folder):New(folder); var opened=new List<Scene>();
            var grid=Open(world)?Open(world):GridIn(EditorSceneManager.OpenScene(EditPath(folder),OpenSceneMode.Additive)); var all=grid.gameObject.scene;
            using var job=new ImportJob("the world",new ImportJob.Stage("Putting tiles away","split",world.tiles.Length,.3));
            job.Begin("split");
            try
            {
                string why=Whole(grid);
                if(why!="") { file.whole=why; Save(file); throw new InvalidDataException(OnlyWhole(world)); }
                if(file.ground.Length!=world.tiles.Length) file.ground=new string[world.tiles.Length];
                for(int i=0;i<grid.tiles.Length;i++) if(grid.tiles[i]) file.ground[i]=AssetDatabase.AssetPathToGUID(AssetDatabase.GetAssetPath(grid.tiles[i].terrainData));
                Save(file); Meet(grid,world,file);
                Store(grid,folder,file,opened,out string across);
                if(across!=null) throw Crossing(world,file,across);
                foreach(var scene in opened) EditorSceneManager.CloseScene(scene,true);
                opened.Clear();
                Stored(all,folder,file);
                job.Finish();
            }
            catch
            {   // The scene with everything in it is still there, and counts.
                foreach(var scene in opened) if(scene.IsValid() && scene.isLoaded) EditorSceneManager.CloseScene(scene,true);
                if(all.IsValid() && all.isLoaded) EditorSceneManager.CloseScene(all,true);
                throw;
            }
        }

        /// <summary>Objects that point across tiles. In a world that is in one scene it stays there. Some tiles alone cannot keep it.</summary>
        internal static Exception Crossing(TerrainStreamer world,WorldFile file,string across)
        {
            if(ByTile(world.folder)) return new InvalidDataException(across+", on another tile. Tiles are kept one by one, so that cannot last. Remove the link, or put both on the same tile.");
            file.whole=Links; Save(file);
            return new InvalidDataException(across+", on another tile. "+OnlyWhole(world));
        }

        /// <summary>Why this grid has to stay in one scene, or nothing.</summary>
        internal static string Whole(TerrainGrid grid) => grid.roadNetwork?Network:grid.tiles.Any(t=>t && !AssetDatabase.IsMainAsset(t.terrainData))?Ground:"";

        /// <summary>What is kept about a world. When someone deleted it, the scenes tell again which tile has which ground, which
        /// folders there are and which tiles are open. Null for a world of an older version.</summary>
        internal static WorldFile Found(TerrainStreamer world)
        {
            string folder=world.folder; var file=FileOf(folder);
            if(file || !ByTile(folder)) return file;
            var ground=All(world).Select(i=>AssetDatabase.GetDependencies(TilePath(folder,world.columns,i),false).FirstOrDefault(p=>AssetDatabase.GetMainAssetTypeAtPath(p)==typeof(TerrainData))).ToArray();
            int gone=Array.IndexOf(ground,null);
            if(gone>=0) throw new InvalidDataException("The scene to edit of a tile, or its terrain data, is missing: "+TilePath(folder,world.columns,gone));
            T Look<T>(string path,Func<TerrainGrid,T> read)
            {
                var scene=SceneManager.GetSceneByPath(path); bool open=scene.isLoaded;
                if(!open) scene=EditorSceneManager.OpenScene(path,OpenSceneMode.Additive);
                try { return read(GridIn(scene)?GridIn(scene):throw new InvalidDataException("There is no terrain grid in "+path+".")); }
                finally { if(!open) EditorSceneManager.CloseScene(scene,true); }
            }
            var folders=Look(FramePath(folder),g=>g.GetComponentsInChildren<Transform>(true).Where(t=>t!=g.transform).Select(t=>WorldItems.PathOf(t,g.transform)).ToList());
            var tiles=Working(folder)?Look(EditPath(folder),g=>All(world).Where(i=>g.tiles[i]).ToList()):new List<int>();
            file=New(folder); file.ground=ground.Select(AssetDatabase.AssetPathToGUID).ToArray(); file.folders=folders; if(tiles.Count<world.tiles.Length) file.open=tiles;
            Save(file);
            return file;
        }

        internal static WorldFile New(string folder)
        {
            var file=ScriptableObject.CreateInstance<WorldFile>();
            AssetDatabase.CreateAsset(file,folder+Kept);
            return file;
        }

        /// <summary>Called after every change: Unity may read an asset again from its file while others are made, and what was not saved would be gone.</summary>
        internal static void Save(WorldFile file) { EditorUtility.SetDirty(file); AssetDatabase.SaveAssetIfDirty(file); }

        /// <summary>The borders of closed tiles follow those of the open ones, so sculpting up to a border leaves no crack.</summary>
        /// <returns>The closed tiles that changed.</returns>
        internal static List<int> Meet(TerrainGrid grid,TerrainStreamer world,WorldFile file)
        {
            var changed=new List<int>(); int columns=grid.columns, rows=grid.rows;
            if(grid.tiles.All(t=>t)) return changed;
            for(int i=0;i<grid.tiles.Length;i++)
            {
                if(grid.tiles[i]) continue;
                int column=i%columns, row=i/columns; TerrainData mine=null; bool any=false;
                for(int dr=-1;dr<=1;dr++) for(int dx=-1;dx<=1;dx++)
                {
                    int x=column+dx, r=row+dr;
                    if(x<0 || r<0 || x>=columns || r>=rows || !grid.tiles[r*columns+x]) continue;
                    if(!mine) mine=AssetDatabase.LoadAssetAtPath<TerrainData>(AssetDatabase.GUIDToAssetPath(file.ground[i]));
                    if(!mine) break;
                    var other=grid.tiles[r*columns+x].terrainData; int n=mine.heightmapResolution, m=other.heightmapResolution;
                    // The shared line: its place in mine and in the other, south first.
                    int w=dx==0?n:1, h=dr==0?n:1;
                    var own=mine.GetHeights(dx>0?n-1:0,dr<0?n-1:0,w,h); var line=other.GetHeights(dx<0?m-1:0,dr>0?m-1:0,dx==0?m:1,dr==0?m:1); float scale=other.size.y/mine.size.y; bool moved=false;
                    for(int k=0;k<Mathf.Max(w,h);k++)
                    {
                        float at=k*(m-1f)/(n-1); int a=Mathf.Min((int)at,m-2); float f=at-a;
                        float want=(dx!=0 && dr!=0?line[0,0]:dx==0?Mathf.Lerp(line[0,a],line[0,a+1],f):Mathf.Lerp(line[a,0],line[a+1,0],f))*scale;
                        ref float now=ref own[dx==0?0:k,dx==0?k:0];
                        if(Mathf.Abs(now-want)*mine.size.y>.002f) { now=want; moved=true; }
                    }
                    if(moved) { mine.SetHeights(dx>0?n-1:0,dr<0?n-1:0,own); any=true; }
                }
                if(any) { EditorUtility.SetDirty(mine); AssetDatabase.SaveAssetIfDirty(mine); changed.Add(i); }
            }
            return changed;
        }

        /// <summary>Makes the tiles again that are older than the world to edit, or all of them when none is. Changes are saved, and what is open is closed at the end.</summary>
        public static TerrainStreamer Update(TerrainStreamer world)
        {
            if(!CanEdit(world)) throw new InvalidDataException("The scene with the editable world is missing: "+(world?EditPath(world.folder):"no world is selected."));
            var file=Found(world); var options=new Streaming.Options { farDetail=file?file.farDetail:0, keepSplines=file && file.keepSplines };
            var grid=Open(world);
            if(!grid && !file) grid=Edit(world);
            if(!grid && Working(world.folder)) grid=Edit(world,!ByTile(world.folder) || file.open.Count==0?null:file.open.ToArray());
            foreach(var scene in Scenes(world)) if(scene.isDirty && !EditorSceneManager.SaveScene(scene)) throw new IOException("Could not save "+scene.path);
            var made=grid?Streaming.Build(grid,options):Streaming.Again(world,options);
            CloseParts(made);
            return made;
        }

        static void CloseParts(TerrainStreamer world)
        {
            foreach(string part in CityImporter.ArcadeParts(world.gameObject.scene)) { var scene=SceneManager.GetSceneByPath(part); if(scene.isLoaded && !scene.isDirty) EditorSceneManager.CloseScene(scene,true); }
        }

        /// <summary>Saves scenes, or not, as the user likes. False when the user wants to stay. A test answers for itself.</summary>
        internal static Func<Scene[],bool> Ask=scenes=>
        {
            if(!Application.isBatchMode) return EditorSceneManager.SaveModifiedScenesIfUserWantsTo(scenes);
            foreach(var scene in scenes) EditorSceneManager.SaveScene(scene);
            return true;
        };

        /// <summary>Closes the editable world and leaves the tiles as they are. Asks about unsaved changes; false when the user stays.</summary>
        public static bool Close(TerrainStreamer world)
        {
            var grid=Open(world);
            if(!grid) return true;
            var file=Found(world); var scenes=Scenes(world).ToList();
            // What was brought in from the main scene is in one file or the other, so both are saved or neither.
            if(WorldOutside.Brought(grid.gameObject.scene).Count>0) scenes.Add(world.gameObject.scene);
            scenes.RemoveAll(s=>!s.isDirty);
            if(scenes.Count>0 && !Ask(scenes.ToArray())) return false;
            WorldOutside.Return(grid.gameObject.scene,world.gameObject.scene);
            // Sculpting is kept either way, so the closed tiles beside it follow now: once this is closed nobody knows that they should.
            if(file && file.ground.Length==grid.tiles.Length) Meet(grid,world,file);
            foreach(var tile in grid.tiles) if(tile && tile.terrainData) AssetDatabase.SaveAssetIfDirty(tile.terrainData);
            foreach(string part in CityImporter.ArcadeParts(world.gameObject.scene)) { var scene=SceneManager.GetSceneByPath(part); if(scene.isLoaded) EditorSceneManager.CloseScene(scene,true); }
            var all=grid.gameObject.scene;
            // Nothing was saved since it was opened, so the scenes of the tiles still have it all.
            if(ByTile(world.folder) && file && Hash(EditPath(world.folder))==file.opened) Dropped(all,world.folder,file); else EditorSceneManager.CloseScene(all,true);
            Show(world);
            return true;
        }

        internal static void Show(TerrainStreamer world) => SceneVisibilityManager.instance.Show(world.gameObject,true);

        /// <summary>The open scenes that belong to the editable world: its own, and those of roads in parts.</summary>
        static IEnumerable<Scene> Scenes(TerrainStreamer world) =>
            new[]{EditPath(world.folder)}.Concat(CityImporter.ArcadeParts(world.gameObject.scene)).Select(SceneManager.GetSceneByPath).Where(s=>s.IsValid() && s.isLoaded);

        /// <summary>Whether there are changes that no file has yet.</summary>
        public static bool Unsaved(TerrainStreamer world)
        {
            var grid=Open(world);
            return grid && (Scenes(world).Any(s=>s.isDirty) || grid.tiles.Any(t=>t && t.terrainData && EditorUtility.IsDirty(t.terrainData)));
        }

        // ---- which side is newer

        public static TilesAre State(TerrainStreamer world)
        {
            if(Unsaved(world)) return TilesAre.Older;
            var behind=Behind(world);
            return behind==null?TilesAre.Unknown:behind.Count==0?TilesAre.Current:TilesAre.Older;
        }

        static string Hash(string path) => AssetDatabase.GetAssetDependencyHash(path).ToString();
        static bool Same(string guid,string hash) { string path=AssetDatabase.GUIDToAssetPath(guid); return hash!="" && path!="" && Hash(path)==hash; }

        /// <summary>The tiles that are older than what they are made from. Null when there is no telling.</summary>
        internal static HashSet<int> Behind(TerrainStreamer world)
        {
            var file=FileOf(world.folder); var found=new HashSet<int>();
            if(!file || file.unity!=Application.unityVersion || file.inputs.Count==0) return null;
            foreach(var input in file.inputs) if(!Same(input.guid,input.hash)) { if(input.tile<0) return new HashSet<int>(All(world)); found.Add(input.tile); }
            foreach(var part in file.parts) if(!Same(part.guid,part.hash)) found.UnionWith(part.tiles);
            if(ByTile(world.folder) && Working(world.folder) && Hash(EditPath(world.folder))!=file.opened) found.UnionWith(Editing(world));
            return found;
        }

        /// <summary>From now until they are finished these tiles count as older, also when something stops the work.</summary>
        internal static void Begun(WorldFile file,ICollection<int> tiles)
        {
            bool changed=false;
            for(int k=0;k<file.inputs.Count;k++) { var input=file.inputs[k]; if(input.hash!="" && (input.tile<0 || tiles.Contains(input.tile))) { input.hash=""; file.inputs[k]=input; changed=true; } }
            if(changed) Save(file);
        }

        /// <summary>Writes down what the tiles were made from. What a tile only points to, as a model, is always current.</summary>
        internal static void Keep(TerrainStreamer world,WorldFile file,Streaming.Options options,ICollection<int> tiles)
        {
            file.unity=Application.unityVersion; file.home=AssetDatabase.AssetPathToGUID(world.gameObject.scene.path);
            file.farDetail=options.farDetail; file.keepSplines=options.keepSplines;
            Save(file); AssetDatabase.SaveAssets();
            WorldFile.Input Note(string path,int tile) => new WorldFile.Input { guid=AssetDatabase.AssetPathToGUID(path), hash=Hash(path), tile=tile };
            bool whole=file.whole!="";
            file.inputs.RemoveAll(k=>whole || k.tile<0 || tiles.Contains(k.tile));
            foreach(int i in tiles)
            {
                string ground=AssetDatabase.GUIDToAssetPath(file.ground[i]);
                if(ground!="") file.inputs.Add(Note(ground,i));
                if(!whole) file.inputs.Add(Note(TilePath(world.folder,world.columns,i),i));
            }
            if(whole) file.inputs.Add(Note(EditPath(world.folder),-1));
            Save(file);
        }

        /// <summary>The ground of these closed tiles followed that of an open one, and their tiles show it already.</summary>
        internal static void Followed(WorldFile file,IEnumerable<int> tiles)
        {
            foreach(int i in tiles) for(int k=0;k<file.inputs.Count;k++) { var input=file.inputs[k]; if(input.tile==i && input.guid==file.ground[i] && input.hash!="") { input.hash=Hash(AssetDatabase.GUIDToAssetPath(input.guid)); file.inputs[k]=input; } }
            Save(file);
        }
    }
}
