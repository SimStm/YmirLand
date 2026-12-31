using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using UnityEngine.Splines;

namespace YmirLand.Editor
{
    /// <summary>Turns an imported grid into tiles that load by distance: a scene for each tile, with the roads, buildings and
    /// trees that stand on it, and a light mesh of every tile for the horizon. The whole grid stays beside them, to edit: see StreamedWorld.</summary>
    public static class Streaming
    {
        const string Menu="Tools/YmirLand/Split World into Tiles", Edit="Tools/YmirLand/Edit Whole World", Anew="Tools/YmirLand/Update Tiles";

        public sealed class Options
        {
            /// <summary>Metres around the player where tiles are loaded. 0 chooses it by the size of the tiles.</summary>
            public float loadDistance;
            /// <summary>Quads on a side of the light mesh of a tile. 0 chooses it by the number of tiles.</summary>
            public int farDetail;
            /// <summary>Side of the picture of the light meshes, for the whole grid.</summary>
            public int farPicture=4096;
            /// <summary>Keep the splines of the simple roads in the tiles. They are for editing: the game runs without them.</summary>
            public bool keepSplines;
        }

        static TerrainGrid Grid => Selection.activeGameObject?Selection.activeGameObject.GetComponentInParent<TerrainGrid>():null;
        /// <summary>The selected world, or the one of the selected grid.</summary>
        static TerrainStreamer World
        {
            get
            {
                var world=Selection.activeGameObject?Selection.activeGameObject.GetComponentInParent<TerrainStreamer>():null;
                return world?world:StreamedWorld.Of(Grid);
            }
        }

        static void Do(Action action)
        {
            try { action(); }
            catch(OperationCanceledException) { }
            catch(Exception e) { EditorUtility.DisplayDialog("YmirLand",e.Message,"OK"); if(!(e is InvalidDataException)) Debug.LogException(e); }
        }

        [MenuItem(Menu,false,90)]
        static void SplitSelected() => Do(()=>
        {
            var grid=Grid;
            if(!grid) throw new InvalidDataException("Select a terrain grid.");
            if(StreamedWorld.IsPart(grid)) throw new InvalidDataException("This world is split already. Choose Update Tiles to make its tiles again.");
            if(grid.tiles!=null && !ImportJob.Agreed($"Split the world into {grid.tiles.Length} tiles that load by distance?","Split",Stages(grid))) return;
            var made=Build(grid);
            if(made) Selection.activeGameObject=made.gameObject;
        });
        [MenuItem(Menu,true)] static bool CanSplit() => Grid && !StreamedWorld.IsPart(Grid);

        [MenuItem(Edit,false,91)]
        static void EditSelected() => Do(()=>Selection.activeGameObject=StreamedWorld.Edit(World).gameObject);
        [MenuItem(Edit,true)] static bool CanEdit() => StreamedWorld.CanEdit(World) && !StreamedWorld.Open(World);

        [MenuItem(Anew,false,92)]
        static void UpdateSelected() => Do(()=>
        {
            var world=World;
            if(ImportJob.Agreed($"Make the {world.tiles.Length} tiles of this world again?","Update",Stages(world))) Selection.activeGameObject=StreamedWorld.Update(world).gameObject;
        });
        [MenuItem(Anew,true)] static bool CanUpdate() => StreamedWorld.CanEdit(World);

        static ImportJob.Stage[] Stages(TerrainGrid grid) => Stages(grid.tiles.Length,CityImporter.ArcadeShapes(grid));

        /// <summary>What an update of this world takes: the tiles that are behind, or all of them.</summary>
        internal static ImportJob.Stage[] Stages(TerrainStreamer world) => Stages(Due(world).Count,Directory.EnumerateFiles(world.folder,"Arcade_*.asset").Any());

        internal static ImportJob.Stage[] Stages(int tiles,bool arcade)
        {
            var list=new List<ImportJob.Stage>();
            if(arcade) list.Add(new ImportJob.Stage("Road network","pieces",tiles,1));
            list.Add(new ImportJob.Stage("Tiles","split",tiles,.35)); list.Add(new ImportJob.Stage("Horizon","horizon",tiles,.03));
            return list.ToArray();
        }

        /// <summary>The tiles that an update makes again: those that are behind and those that are being edited. All of them when none is, or when there is no telling.</summary>
        internal static SortedSet<int> Due(TerrainStreamer world)
        {
            var behind=StreamedWorld.Behind(world); var all=Enumerable.Range(0,world.tiles.Length);
            if(behind==null || !StreamedWorld.ByTile(world.folder) || !File.Exists(world.folder+"/Horizon.asset")) return new SortedSet<int>(all);
            var due=new SortedSet<int>(behind); due.UnionWith(StreamedWorld.Editing(world));
            return due.Count>0?due:new SortedSet<int>(all);
        }

        internal const string NeedsNewer="Splitting roads of Arcade Road Builder into tiles needs a newer version of that asset. Update it, or import the roads as simple roads.";

        /// <summary>What the tiles of one run are made from.</summary>
        sealed class Work
        {
            public string folder; public Scene home; public Vector3 at; public int columns, rows; public float size; public int samples; public Options options; public WorldFile file;
            public GameObject[] roots;                              // tiles that are open, each under a root
            public SortedSet<int> due; public bool all; public RoadPieces pieces; public Horizon horizon;
            public List<int> followed=new List<int>();              // closed tiles whose border went along with the ground beside it
            public Dictionary<int,Mesh> far; public Material look;   // light meshes
            public readonly List<Scene> opened=new List<Scene>();
            public readonly Dictionary<string,(int n,int tile)> uses=new Dictionary<string,(int,int)>();
            public readonly SortedSet<string> groups=new SortedSet<string>(StringComparer.Ordinal);
            public readonly TerrainStreamer.Tile[] made; public readonly bool byTile;
            public Work(string folder,Scene home,Vector3 at,int columns,int rows,float size,Options options,WorldFile file,bool byTile)
            { this.folder=folder; this.home=home; this.at=at; this.columns=columns; this.rows=rows; this.size=size; this.options=options; this.file=file; this.byTile=byTile; made=new TerrainStreamer.Tile[columns*rows]; roots=new GameObject[columns*rows]; }
        }

        /// <summary>Builds the scenes. Each tile also gets a scene to edit, in a new folder, and a TerrainStreamer takes the place
        /// of the grid. Run it on the grid that StreamedWorld.Edit opened to build again after a change.</summary>
        public static TerrainStreamer Build(TerrainGrid grid,Options options=null)
        {
            options=options??new Options();
            if(Application.isPlaying) throw new InvalidDataException("Leave Play mode first.");
            string folder=grid?StreamedWorld.FolderOf(grid.gameObject.scene):null; bool again=folder!=null, some=again && StreamedWorld.ByTile(folder);
            if(grid.tiles==null || grid.tiles.Length==0 || grid.tiles.Any(t=>t?!t.terrainData:!some) || !grid.tiles.Any(t=>t)) throw new InvalidDataException("The grid has tiles missing.");
            if(grid.transform.parent || grid.transform.rotation!=Quaternion.identity || grid.transform.lossyScale!=Vector3.one)
                throw new InvalidDataException("Keep the root of the grid without a parent, a rotation or a scale.");
            if(CityImporter.ArcadeShapes(grid) && !CityImporter.ArcadeSplits) throw new InvalidDataException(NeedsNewer);
            if(grid.roadNetwork && (grid.roadNetwork.transform.parent || grid.roadNetwork.scene!=grid.gameObject.scene))
                throw new InvalidDataException("Keep the road network without a parent, in the scene of the grid.");
            string name=grid.name;   // the grid itself is gone once its scene closes
            var whole=grid.gameObject.scene; var home=whole; bool part=grid.tiles.Any(t=>!t);
            TerrainStreamer world=null;
            if(again)
            {
                world=StreamedWorld.In(folder);
                if(!world) throw new InvalidDataException("Open the scene with the world of these tiles too, so it can be updated.");
                home=world.gameObject.scene;
                if(part && grid.transform.position!=world.transform.position) throw new InvalidDataException("The terrain was moved. While only some tiles are open it has to stay where the others are.");
            }
            else
            {
                if(string.IsNullOrEmpty(home.path)) throw new InvalidDataException("Save the scene first.");
                folder=AssetDatabase.GenerateUniqueAssetPath(Path.GetDirectoryName(home.path).Replace('\\','/')+"/"+grid.name+" Streamed");
                AssetDatabase.CreateFolder(Path.GetDirectoryName(folder).Replace('\\','/'),Path.GetFileName(folder));
            }
            // Asked before the grid moves away from the scene that a map in parts belongs to.
            bool roads=CityImporter.ArcadeShapes(grid);
            var active=SceneManager.GetActiveScene(); var file=again?StreamedWorld.Found(world):null; bool known=file;
            string source=StreamedWorld.EditPath(folder), copy=null;
            var due=part?Due(world):new SortedSet<int>(Enumerable.Range(0,grid.tiles.Length));
            Work work=null;
            using var job=new ImportJob("tiles",Stages(due.Count,roads));
            try
            {
                if(!file) file=StreamedWorld.New(folder);
                string why=StreamedWorld.Whole(grid);
                // The scene that an older version left is taken apart below, so it stays as a copy.
                if(again && !some && file.whole=="" && why=="") copy=StreamedWorld.Copied(folder);
                if(!again)
                {
                    whole=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Additive);
                    SceneManager.MoveGameObjectToScene(grid.gameObject,whole);
                    if(grid.roadNetwork) SceneManager.MoveGameObjectToScene(grid.roadNetwork,whole);
                }
                AssetDatabase.SaveAssets();
                if(!EditorSceneManager.SaveScene(whole,source)) throw new IOException("Could not save "+source);
                if(file.ground.Length!=grid.tiles.Length) file.ground=new string[grid.tiles.Length];
                for(int i=0;i<grid.tiles.Length;i++) if(grid.tiles[i]) file.ground[i]=AssetDatabase.IsMainAsset(grid.tiles[i].terrainData)?AssetDatabase.AssetPathToGUID(AssetDatabase.GetAssetPath(grid.tiles[i].terrainData)):"";
                StreamedWorld.Save(file);
                var followed=part?StreamedWorld.Meet(grid,world,file):new List<int>();

                work=new Work(folder,home,grid.transform.position,grid.columns,grid.rows,grid.tiles.First(t=>t).terrainData.size.x,options,file,why=="") { due=due, all=due.Count==grid.tiles.Length, samples=grid.Samples, followed=followed };
                var terrains=(Terrain[])grid.tiles.Clone();
                Count(work,terrains); Lonely(work);
                if(roads) work.pieces=new RoadPieces(work.columns,work.rows,work.size,work.at,home,grid.roadNetwork,file,work.all?null:work.due,folder,work.opened);
                work.all=work.due.Count==terrains.Length;
                string across=null;
                if(why=="")
                {
                    job.Begin("split");
                    work.roots=StreamedWorld.Store(grid,folder,file,work.opened,out across);
                    if(across!=null && part) throw StreamedWorld.Crossing(world,file,across);
                    if(across!=null) Debug.LogWarning("YmirLand: "+across+", on another tile. The world to edit stays in one scene, which keeps that. In the tiles the link is lost.");
                }
                else work.roots=WorldItems.Sort(grid,file.folders,file.folders=new List<string>());
                StreamedWorld.Save(file);
                Tiles(work);
                // From here on nothing can be cancelled: the scene with everything in it goes away.
                if(across!=null || why!="")
                {   // The file has it all together.
                    file.whole=why!=""?why:StreamedWorld.Links; StreamedWorld.Save(file);
                    EditorSceneManager.CloseScene(whole,true);
                    foreach(var one in Enumerable.Range(0,terrains.Length)) AssetDatabase.DeleteAsset(StreamedWorld.TilePath(folder,work.columns,one));
                    AssetDatabase.DeleteAsset(StreamedWorld.FramePath(folder)); file.open.Clear(); file.opened=""; StreamedWorld.Save(file);
                }
                else StreamedWorld.Stored(whole,folder,file);
                return Done(work,world,name,job);
            }
            catch
            {
                if(work!=null) foreach(var scene in work.opened) if(scene.IsValid() && scene.isLoaded) EditorSceneManager.CloseScene(scene,true);
                if(copy!=null) AssetDatabase.DeleteAsset(copy);
                var open=SceneManager.GetSceneByPath(source);
                if(File.Exists(source))
                {   // Everything back in its place, from the file.
                    if(open.IsValid()) EditorSceneManager.CloseScene(open,true);
                    open=EditorSceneManager.OpenScene(source,OpenSceneMode.Additive);
                    if(!again)
                    {
                        foreach(var item in open.GetRootGameObjects()) SceneManager.MoveGameObjectToScene(item,home);
                        EditorSceneManager.CloseScene(open,true);
                        AssetDatabase.DeleteAsset(folder);
                    }
                    else if(!known) AssetDatabase.DeleteAsset(AssetDatabase.GetAssetPath(file));
                }
                throw;
            }
            finally
            {
                if(active.IsValid() && active.isLoaded) SceneManager.SetActiveScene(active);
            }
        }

        /// <summary>Makes tiles again from the scenes to edit, one at a time, with the world closed.</summary>
        internal static TerrainStreamer Again(TerrainStreamer world,Options options)
        {
            var active=SceneManager.GetActiveScene(); var file=StreamedWorld.FileOf(world.folder); var due=Due(world); bool roads=CityImporter.ArcadeParts(world.gameObject.scene).Length>0;
            if(roads && !CityImporter.ArcadeSplits) throw new InvalidDataException(NeedsNewer);
            var work=new Work(world.folder,world.gameObject.scene,world.transform.position,world.columns,world.rows,world.tileSize,options,file,true) { due=due, all=due.Count==world.tiles.Length };
            using var job=new ImportJob("tiles",Stages(due.Count,roads));
            try
            {
                Count(work,new Terrain[world.tiles.Length]); Lonely(work);
                if(roads) work.pieces=new RoadPieces(work.columns,work.rows,work.size,work.at,work.home,null,file,work.all?null:work.due,world.folder,work.opened);
                work.all=work.due.Count==world.tiles.Length;
                Tiles(work);
                return Done(work,world,world.name,job);
            }
            catch
            {
                foreach(var scene in work.opened) if(scene.IsValid() && scene.isLoaded) EditorSceneManager.CloseScene(scene,true);
                throw;
            }
            finally { if(active.IsValid() && active.isLoaded) SceneManager.SetActiveScene(active); }
        }

        /// <summary>Puts the finished tiles into the world in the scene.</summary>
        static TerrainStreamer Done(Work work,TerrainStreamer world,string name,ImportJob job)
        {
            var options=work.options; bool first=!world;
            if(first)
            {
                world=new GameObject(name,typeof(TerrainStreamer)).GetComponent<TerrainStreamer>();
                SceneManager.MoveGameObjectToScene(world.gameObject,work.home);
                world.loadDistance=options.loadDistance>0?options.loadDistance:Mathf.Clamp(Mathf.Round(work.size*1.5f/50)*50,1000,6000);
                world.margin=Mathf.Round(Mathf.Min(500,work.size*.25f));
                world.solidDistance=Mathf.Min(600,world.loadDistance);
                // Tens of kilometres from the origin everything trembles, so a wide world comes back to it by itself.
                if(work.size*Mathf.Max(work.columns,work.rows)>CityImporter.Wide) world.recentreDistance=5000;
            }
            if(work.all)
            {
                for(int k=world.transform.childCount-1;k>=0;k--) UnityEngine.Object.DestroyImmediate(world.transform.GetChild(k).gameObject);
                world.transform.position=work.at;
                world.folder=work.folder; world.columns=work.columns; world.rows=work.rows; world.tileSize=work.size;
                world.tiles=work.made;
                var far=new GameObject("Horizon");
                far.transform.SetParent(world.transform,false);
                for(int i=0;i<world.tiles.Length;i++)
                {
                    var piece=new GameObject($"Far_{i%work.columns}_{i/work.columns}",typeof(MeshFilter),typeof(MeshRenderer));
                    piece.transform.SetParent(far.transform,false);
                    piece.transform.localPosition=work.made[i].corner;
                    var renderer=piece.GetComponent<MeshRenderer>();
                    renderer.shadowCastingMode=ShadowCastingMode.Off;
                    world.tiles[i].far=renderer;
                }
            }
            else foreach(int i in work.due) { var far=world.tiles[i].far; world.tiles[i]=work.made[i]; world.tiles[i].far=far; }
            foreach(var light in work.far)
            {
                var renderer=world.tiles[light.Key].far; if(!renderer) continue;
                renderer.GetComponent<MeshFilter>().sharedMesh=light.Value; renderer.sharedMaterial=work.look;
            }
            // New folders join the list, and distances that were chosen stay.
            var chosen=world.groups.GroupBy(g=>g.name).ToDictionary(g=>g.Key,g=>g.First().distance); if(!work.all) work.groups.UnionWith(chosen.Keys);
            world.groups=work.groups.Select(g=>new TerrainStreamer.Group { name=g, distance=chosen.TryGetValue(g,out float d)?d:0 }).ToArray();
            EditorUtility.SetDirty(world);
            EditorSceneManager.MarkSceneDirty(world.gameObject.scene);
            StreamedWorld.Followed(work.file,work.followed.Where(i=>!work.due.Contains(i)));
            StreamedWorld.Keep(world,work.file,options,work.due);
            StreamedWorld.Show(world);
            // Tiles of an older split whose folder is gone go too: one missing scene is enough for a build to fail.
            EditorBuildSettings.scenes=EditorBuildSettings.scenes.Where(s=>!s.path.StartsWith(work.folder+"/") && (!s.path.Contains(" Streamed/Tile_") || File.Exists(s.path)))
                .Concat(world.tiles.Select(t=>new EditorBuildSettingsScene(t.scene,true))).ToArray();
            job.Finish();
            return world;
        }

        /// <summary>How many tiles use each layer and picture. Closed tiles are asked through their files, without loading them.</summary>
        static void Count(Work work,Terrain[] terrains)
        {
            var pictures=new Dictionary<string,string[]>();
            string[] In(string file,string kind) => AssetDatabase.GetDependencies(file,false).Where(p=>kind==null?p.EndsWith(".terrainlayer",StringComparison.OrdinalIgnoreCase):p!=file).ToArray();
            for(int i=0;i<terrains.Length;i++)
            {
                string ground=AssetDatabase.GUIDToAssetPath(work.file.ground[i]);
                var layers=ground==""?terrains[i].terrainData.terrainLayers.Where(l=>l).Select(AssetDatabase.GetAssetPath).Where(p=>p!="").Distinct().ToArray():In(ground,null);
                var all=new HashSet<string>(layers);
                foreach(string layer in layers) { if(!pictures.TryGetValue(layer,out var own)) pictures[layer]=own=In(layer,""); all.UnionWith(own); }
                foreach(string path in all) work.uses[path]=(work.uses.TryGetValue(path,out var n)?n.n+1:1,i);
            }
        }

        static bool Lone(Work work,UnityEngine.Object asset) => work.uses.TryGetValue(AssetDatabase.GetAssetPath(asset),out var use) && use.n==1;

        /// <summary>A tile takes what only it uses out of the memory when it leaves. When another tile began to use the same, both have to know.</summary>
        static void Lonely(Work work)
        {
            foreach(var lone in work.file.lone) if(work.uses.TryGetValue(lone.path,out var now) && now.n>1) work.due.Add(lone.tile);
            work.file.lone=work.uses.Where(u=>u.Value.n==1).Select(u=>new WorldFile.Lone { path=u.Key, tile=u.Value.tile }).ToList(); StreamedWorld.Save(work.file);
        }

        static void Tiles(Work work)
        {
            StreamedWorld.Begun(work.file,work.due);
            work.horizon=new Horizon(work.folder,work.columns,work.rows,work.size,work.file,work.options,work.all,work.samples);
            int count=0;
            foreach(int i in work.due)
            {
                ImportJob.Tell("split",.3+.7*count++/work.due.Count);
                var from=work.roots[i]; Scene stored=default; bool closed=!from;
                if(work.byTile)
                {
                    stored=closed?EditorSceneManager.OpenScene(StreamedWorld.TilePath(work.folder,work.columns,i),OpenSceneMode.Additive):from.scene;
                    if(closed) { work.opened.Add(stored); from=stored.GetRootGameObjects().Single(); }
                }
                var ground=Tile(work,i,from.transform);
                if(work.byTile) { EditorSceneManager.CloseScene(stored,true); work.opened.Remove(stored); }   // its pieces moved to the tile; the file has them all
                if(closed) { foreach(var map in ground.alphamapTextures) Resources.UnloadAsset(map); Resources.UnloadAsset(ground); }
            }
            work.pieces?.Close();
            foreach(int i in work.followed) if(!work.due.Contains(i)) work.horizon.Follow(i);
            ImportJob.Tell("horizon",0);
            work.far=work.horizon.Finish(out work.look);
        }

        /// <summary>Makes the scene of a tile out of what is under a root.</summary>
        static TerrainData Tile(Work work,int i,Transform from)
        {
            int x=i%work.columns, row=i/work.columns; string folder=work.folder;
            var corner=new Vector3(x*work.size,0,(work.rows-1-row)*work.size);
            var terrain=from.Cast<Transform>().Select(t=>t.GetComponent<Terrain>()).First(t=>t); var data=terrain.terrainData;
            work.horizon.Add(i,terrain);
            foreach(string old in Directory.GetFiles(folder,$"Roads_{x}_{row}*.asset")) if(System.Text.RegularExpressions.Regex.IsMatch(Path.GetFileName(old),$@"^Roads_{x}_{row}(_\d+)?\.asset$")) AssetDatabase.DeleteAsset(old.Replace('\\','/'));
            var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Additive);
            work.opened.Add(scene);
            var root=new GameObject($"Tile_{x}_{row}",typeof(StreamedTile)).GetComponent<StreamedTile>();
            SceneManager.MoveGameObjectToScene(root.gameObject,scene);
            root.transform.position=work.at+corner;
            var box=new Bounds(corner+data.bounds.center,data.bounds.size);

            terrain.transform.SetParent(null,true);
            SceneManager.MoveGameObjectToScene(terrain.gameObject,scene);
            terrain.transform.SetParent(root.transform,true);
            root.terrain=terrain;
            root.ground=terrain.GetComponent<TerrainCollider>();
            if(root.ground) root.ground.enabled=false;   // the streamer switches it on near the player
            var own=Assets(terrain).Where(a=>a==data || AssetDatabase.GetAssetPath(a)==AssetDatabase.GetAssetPath(data) || Lone(work,a)).Distinct().ToList();
            var content=new List<GameObject>(); int files=0; var groups=new List<StreamedTile.Group>();
            void Group(string name,int first) { if(content.Count>first && name!="") { groups.Add(new StreamedTile.Group { name=name, cells=Cells(content.Skip(first),root.transform) }); work.groups.Add(name); } }

            void Fill(Transform folderFrom,Transform place,string group)
            {
                int first=content.Count;
                var inside=folderFrom.Cast<Transform>().ToArray();
                bool IsFolder(Transform t) => t.name.StartsWith(WorldItems.Mark) && t.GetComponents<Component>().All(c=>c is Transform || c is CityColliders);
                var items=inside.Where(t=>!IsFolder(t)).ToList();
                foreach(var item in items) foreach(var r in item.GetComponentsInChildren<Renderer>())
                {
                    var b=r.bounds; b.center-=work.at; box.Encapsulate(b);
                }
                // The roads of a country come joined, without splines.
                bool joined=place.name.StartsWith("YmirLand Roads") && !items.Any(t=>t.GetComponent<SplineContainer>()), keep=true;
                if(items.Count>0 && place!=root.transform && items.All(t=>t.gameObject.activeSelf && t.GetComponent<MeshFilter>() && (joined || t.GetComponent<SplineContainer>())))
                {
                    string file=$"{folder}/Roads_{x}_{row}{(files==0?"":"_"+files)}.asset"; files++;
                    var parts=Combine(items,root.transform,file,place);
                    own.AddRange(parts.Select(p=>(UnityEngine.Object)p.GetComponent<MeshFilter>().sharedMesh));
                    content.AddRange(parts);
                    if(joined || !work.options.keepSplines) keep=false;
                    else foreach(var item in items) { UnityEngine.Object.DestroyImmediate(item.GetComponent<MeshRenderer>()); UnityEngine.Object.DestroyImmediate(item.GetComponent<MeshFilter>()); }
                }
                if(keep) foreach(var item in items)
                {
                    item.SetParent(null,true);
                    SceneManager.MoveGameObjectToScene(item.gameObject,scene);
                    item.SetParent(place,true);
                    // A tile moves to its place when it loads, which joined static meshes cannot do.
                    foreach(var one in item.GetComponentsInChildren<Transform>(true))
                    {
                        var flags=GameObjectUtility.GetStaticEditorFlags(one.gameObject);
                        if((flags&StaticEditorFlags.BatchingStatic)!=0) GameObjectUtility.SetStaticEditorFlags(one.gameObject,flags&~StaticEditorFlags.BatchingStatic);
                    }
                    if(item.gameObject.activeSelf) content.Add(item.gameObject);   // what was switched off stays so
                }
                Group(group==""?"Other":group,first);
                foreach(var sub in inside.Where(IsFolder))
                {
                    var next=new GameObject(sub.name.Substring(WorldItems.Mark.Length)).transform;
                    SceneManager.MoveGameObjectToScene(next.gameObject,scene);
                    next.SetParent(place,false);
                    if(sub.rotation!=Quaternion.identity || sub.lossyScale!=Vector3.one) { next.SetPositionAndRotation(sub.position,sub.rotation); next.localScale=place.lossyScale==Vector3.one?sub.lossyScale:sub.localScale; }
                    Fill(sub,next,group==""?next.name:group+"/"+next.name);
                    var solid=sub.GetComponent<CityColliders>();
                    if(solid)
                    {
                        var copy=next.gameObject.AddComponent<CityColliders>();
                        WorldItems.Follow(solid,copy); WorldItems.Solid(copy);
                    }
                    WorldItems.Same(sub.gameObject,next.gameObject);
                }
            }
            Fill(from,root.transform,"");

            int roads=content.Count;
            work.pieces?.Place(i,root,work.at,content,own,ref box,a=>Lone(work,a));
            Group("Arcade Roads",roads);
            foreach(var item in content) item.SetActive(false);   // shown a few at a time
            root.content=content.ToArray(); root.own=own.ToArray(); root.groups=groups.ToArray();
            string path=$"{folder}/Tile_{x}_{row}.unity";
            if(!EditorSceneManager.SaveScene(scene,path)) throw new IOException("Could not save "+path);
            EditorSceneManager.CloseScene(scene,true);
            work.opened.Remove(scene);
            foreach(var mesh in own.OfType<Mesh>()) Resources.UnloadAsset(mesh);
            work.made[i]=new TerrainStreamer.Tile { scene=path, bounds=box, corner=corner };
            return data;
        }

        /// <summary>Things in squares of 64 m, by their middle. Each knows how far it reaches.</summary>
        static StreamedTile.Cell[] Cells(IEnumerable<GameObject> items,Transform root)
        {
            const float side=64; var cells=new SortedDictionary<(int,int),(Bounds box,List<GameObject> items)>();
            foreach(var item in items)
            {
                bool on=item.activeSelf; if(!on) item.SetActive(true);   // what is off tells nothing about its size
                var box=WorldItems.Box(item.transform); if(!on) item.SetActive(false);
                box.center-=root.position; var key=(Mathf.FloorToInt(box.center.x/side),Mathf.FloorToInt(box.center.z/side));
                if(!cells.TryGetValue(key,out var cell)) cells[key]=cell=(box,new List<GameObject>()); else { cell.box.Encapsulate(box); cells[key]=cell; }
                cell.items.Add(item);
            }
            return cells.Values.Select(c=>new StreamedTile.Cell { area=new Rect(c.box.min.x,c.box.min.z,c.box.size.x,c.box.size.z), items=c.items.ToArray() }).ToArray();
        }

        static IEnumerable<UnityEngine.Object> Assets(Terrain terrain)
        {
            var data=terrain.terrainData;
            yield return data;
            foreach(var map in data.alphamapTextures) yield return map;
            foreach(var layer in data.terrainLayers.Where(l=>l).Distinct())
            {
                yield return layer;
                if(layer.diffuseTexture) yield return layer.diffuseTexture;
            }
        }

        /// <summary>One mesh for all the roads of a tile with the same surface, in the space of the tile.</summary>
        static List<GameObject> Combine(List<Transform> roads,Transform root,string path,Transform place)
        {
            var file=ScriptableObject.CreateInstance<CityMeshes>();
            AssetDatabase.CreateAsset(file,path);
            var made=new List<GameObject>();
            foreach(var kind in roads.GroupBy(r=>r.GetComponent<MeshRenderer>().sharedMaterial))
            {
                var parts=kind.Select(r=>new CombineInstance { mesh=r.GetComponent<MeshFilter>().sharedMesh, transform=root.worldToLocalMatrix*r.localToWorldMatrix }).ToArray();
                var mesh=new Mesh { name=kind.Key?kind.Key.name:"road", indexFormat=parts.Sum(c=>(long)c.mesh.vertexCount)>65535?IndexFormat.UInt32:IndexFormat.UInt16 };
                mesh.CombineMeshes(parts,true,true);
                mesh.UploadMeshData(true);   // no second copy in memory for scripts
                AssetDatabase.AddObjectToAsset(mesh,file);
                var item=new GameObject(mesh.name,typeof(MeshFilter),typeof(MeshRenderer));
                SceneManager.MoveGameObjectToScene(item,place.gameObject.scene);
                item.transform.SetPositionAndRotation(root.position,root.rotation);
                item.transform.SetParent(place,true);
                item.GetComponent<MeshFilter>().sharedMesh=mesh;
                item.GetComponent<MeshRenderer>().sharedMaterial=kind.Key;
                made.Add(item);
            }
            AssetDatabase.SaveAssetIfDirty(file);
            return made;
        }

        /// <summary>The picture of the map over the whole grid, for the terrain shader. Null when a tile has none.</summary>
        internal static Texture2D GridPicture(TerrainGrid grid,string folder)
        {
            var known=AssetDatabase.LoadAssetAtPath<Texture2D>(folder+"/Picture.png");
            // A new import brings new pictures.
            if(known && !grid.tiles.Any(t=> { var layer=Ground.PictureOf(t); return layer && layer.diffuseTexture && File.GetLastWriteTimeUtc(AssetDatabase.GetAssetPath(layer.diffuseTexture))>File.GetLastWriteTimeUtc(folder+"/Picture.png"); })) return known;
            if(grid.tiles.Any(t=> { var layer=Ground.PictureOf(t); return !layer || !layer.diffuseTexture; })) return null;
            int side=Ground.PictureOf(grid.tiles[0]).diffuseTexture.width*Mathf.NextPowerOfTwo(Mathf.Max(grid.columns,grid.rows));
            var picture=new MapPicture(grid.columns,grid.rows,Mathf.Min(side,8192));
            for(int i=0;i<grid.tiles.Length;i++) picture.Put(i,grid.tiles[i]);
            return picture.Save(folder+"/Picture.png");
        }
    }
}
