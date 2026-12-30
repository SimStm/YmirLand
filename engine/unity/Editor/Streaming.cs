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
    /// trees that stand on it, and a light mesh of every tile for the horizon. The whole grid stays in Source.unity.</summary>
    public static class Streaming
    {
        const string Menu="Tools/YmirLand/Stream Terrain Grid", Open="Tools/YmirLand/Open Streamed Grid to Edit";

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

        [MenuItem(Menu,false,90)]
        static void Selected()
        {
            var grid=Selection.activeGameObject?Selection.activeGameObject.GetComponentInParent<TerrainGrid>():null;
            try
            {
                if(!grid) throw new InvalidDataException("Select a terrain grid.");
                if(grid.tiles!=null && !ImportJob.Agreed($"Split {grid.tiles.Length} tiles into scenes that load by distance?",Stages(grid))) return;
                var made=Build(grid);
                if(made) Selection.activeGameObject=made.gameObject;
            }
            catch(OperationCanceledException) { }
            catch(Exception e) { EditorUtility.DisplayDialog("YmirLand",e.Message,"OK"); if(!(e is InvalidDataException)) Debug.LogException(e); }
        }

        [MenuItem(Open,false,91)]
        static void OpenSource()
        {
            var world=Selection.activeGameObject?Selection.activeGameObject.GetComponentInParent<TerrainStreamer>():null;
            if(!world || !File.Exists(world.folder+"/Source.unity")) { EditorUtility.DisplayDialog("YmirLand","Select a streamed terrain.","OK"); return; }
            EditorSceneManager.OpenScene(world.folder+"/Source.unity",OpenSceneMode.Additive);
        }

        static ImportJob.Stage[] Stages(TerrainGrid grid)
        {
            int tiles=grid.tiles.Length;
            var list=new List<ImportJob.Stage> { new ImportJob.Stage("Horizon","horizon",tiles,.05) };
            if(CityImporter.ArcadeShapes(grid)) list.Add(new ImportJob.Stage("Road network","pieces",tiles,1));
            list.Add(new ImportJob.Stage("Tiles","split",tiles,.3));
            return list.ToArray();
        }

        internal const string NeedsNewer="Splitting roads of Arcade Road Builder into tiles needs a newer version of that asset. Update it, or import the roads as simple roads.";

        /// <summary>Builds the scenes. The grid moves to Source.unity, in a new folder, and a TerrainStreamer takes its place
        /// in the scene. Run it on the grid of a Source.unity to build again after a change.</summary>
        public static TerrainStreamer Build(TerrainGrid grid,Options options=null)
        {
            options=options??new Options();
            if(Application.isPlaying) throw new InvalidDataException("Leave Play mode first.");
            if(grid.tiles==null || grid.tiles.Length==0 || grid.tiles.Any(t=>!t || !t.terrainData)) throw new InvalidDataException("The grid has tiles missing.");
            if(grid.transform.parent || grid.transform.rotation!=Quaternion.identity || grid.transform.lossyScale!=Vector3.one)
                throw new InvalidDataException("Keep the root of the grid without a parent, a rotation or a scale.");
            if(CityImporter.ArcadeShapes(grid) && !CityImporter.ArcadeSplits) throw new InvalidDataException(NeedsNewer);
            if(grid.roadNetwork && (grid.roadNetwork.transform.parent || grid.roadNetwork.scene!=grid.gameObject.scene))
                throw new InvalidDataException("Keep the road network without a parent, in the scene of the grid.");
            // Asked before the grid moves away from the scene that a map in parts belongs to.
            Scene? roads=CityImporter.ArcadeShapes(grid)?CityImporter.ArcadeHome(grid):(Scene?)null;
            string name=grid.name;   // the grid itself is gone once its scene closes
            var home=grid.gameObject.scene;
            bool again=Path.GetFileName(home.path)=="Source.unity";
            TerrainStreamer world=null;
            string folder;
            if(again)
            {
                folder=Path.GetDirectoryName(home.path).Replace('\\','/');
                world=UnityEngine.Object.FindObjectsByType<TerrainStreamer>(FindObjectsInactive.Include,FindObjectsSortMode.None).FirstOrDefault(w=>w.folder==folder);
                if(!world) throw new InvalidDataException("Open the scene that has the streamed terrain too, so it can be updated.");
            }
            else
            {
                if(string.IsNullOrEmpty(home.path)) throw new InvalidDataException("Save the scene first.");
                folder=AssetDatabase.GenerateUniqueAssetPath(Path.GetDirectoryName(home.path).Replace('\\','/')+"/"+grid.name+" Streamed");
                AssetDatabase.CreateFolder(Path.GetDirectoryName(folder).Replace('\\','/'),Path.GetFileName(folder));
            }
            var active=SceneManager.GetActiveScene();
            string source=folder+"/Source.unity";
            var opened=new List<Scene>();
            using var job=new ImportJob("streamed terrain",Stages(grid));
            try
            {
                job.Begin("horizon");
                var whole=home;
                if(!again)
                {
                    whole=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Additive);
                    SceneManager.MoveGameObjectToScene(grid.gameObject,whole);
                    if(grid.roadNetwork) SceneManager.MoveGameObjectToScene(grid.roadNetwork,whole);
                }
                AssetDatabase.SaveAssets();
                if(!EditorSceneManager.SaveScene(whole,source)) throw new IOException("Could not save "+source);
                var made=Split(grid,folder,options,opened,roads);
                EditorSceneManager.CloseScene(SceneManager.GetSceneByPath(source),true);   // its pieces moved to the tiles; the file has them all

                if(!world)
                {
                    world=new GameObject(name,typeof(TerrainStreamer)).GetComponent<TerrainStreamer>();
                    SceneManager.MoveGameObjectToScene(world.gameObject,home);
                    world.loadDistance=options.loadDistance>0?options.loadDistance:Mathf.Clamp(made.tileSize*1.5f,1000,6000);
                    world.margin=Mathf.Min(500,made.tileSize*.25f);
                    world.solidDistance=Mathf.Min(600,world.loadDistance);
                    // Tens of kilometres from the origin everything trembles, so a wide world comes back to it by itself.
                    if(made.tileSize*Mathf.Max(made.columns,made.rows)>CityImporter.Wide) world.recentreDistance=5000;
                }
                else for(int k=world.transform.childCount-1;k>=0;k--) UnityEngine.Object.DestroyImmediate(world.transform.GetChild(k).gameObject);
                world.transform.position=made.at;
                world.folder=folder; world.columns=made.columns; world.rows=made.rows; world.tileSize=made.tileSize;
                world.tiles=made.tiles;
                var far=new GameObject("Horizon");
                far.transform.SetParent(world.transform,false);
                for(int i=0;i<world.tiles.Length;i++)
                {
                    var piece=new GameObject($"Far_{i%made.columns}_{i/made.columns}",typeof(MeshFilter),typeof(MeshRenderer));
                    piece.transform.SetParent(far.transform,false);
                    piece.transform.localPosition=made.tiles[i].corner;
                    piece.GetComponent<MeshFilter>().sharedMesh=made.far[i];
                    var renderer=piece.GetComponent<MeshRenderer>();
                    renderer.sharedMaterial=made.material;
                    renderer.shadowCastingMode=ShadowCastingMode.Off;
                    world.tiles[i].far=renderer;
                }
                EditorUtility.SetDirty(world);
                EditorSceneManager.MarkSceneDirty(world.gameObject.scene);
                // Tiles of an older split whose folder is gone go too: one missing scene is enough for a build to fail.
                EditorBuildSettings.scenes=EditorBuildSettings.scenes.Where(s=>!s.path.StartsWith(folder+"/") && (!s.path.Contains(" Streamed/Tile_") || File.Exists(s.path)))
                    .Concat(world.tiles.Select(t=>new EditorBuildSettingsScene(t.scene,true))).ToArray();
                job.Finish();
                return world;
            }
            catch
            {
                foreach(var scene in opened) if(scene.IsValid() && scene.isLoaded) EditorSceneManager.CloseScene(scene,true);
                var whole=SceneManager.GetSceneByPath(source);
                if(whole.IsValid()) EditorSceneManager.CloseScene(whole,true);
                if(File.Exists(source))
                {   // Everything back in its place, from the file.
                    whole=EditorSceneManager.OpenScene(source,OpenSceneMode.Additive);
                    if(!again)
                    {
                        foreach(var item in whole.GetRootGameObjects()) SceneManager.MoveGameObjectToScene(item,home);
                        EditorSceneManager.CloseScene(whole,true);
                        AssetDatabase.DeleteAsset(folder);
                    }
                }
                throw;
            }
            finally
            {
                if(active.IsValid() && active.isLoaded) SceneManager.SetActiveScene(active);
            }
        }

        sealed class Made
        {
            public Vector3 at; public int columns, rows; public float tileSize;
            public TerrainStreamer.Tile[] tiles; public Mesh[] far; public Material material;
        }

        static Made Split(TerrainGrid grid,string folder,Options options,List<Scene> opened,Scene? roads)
        {
            int count=grid.tiles.Length;
            float size=grid.tiles[0].terrainData.size.x;
            var made=new Made { at=grid.transform.position, columns=grid.columns, rows=grid.rows, tileSize=size, tiles=new TerrainStreamer.Tile[count] };
            made.far=Far(grid,folder,options,out made.material);

            // What stands on the terrain goes to the tile below its middle.
            var groups=new List<Transform>();
            foreach(Transform child in grid.transform) if(!child.GetComponent<Terrain>()) groups.Add(child);
            var inside=new List<Transform>[count,Math.Max(1,groups.Count)];
            for(int g=0;g<groups.Count;g++)
            {
                bool whole=groups[g].childCount==0 || groups[g].GetComponent<Renderer>();
                foreach(var item in whole?new[]{groups[g]}:groups[g].Cast<Transform>().ToArray())
                {
                    var p=Middle(item)-grid.transform.position;
                    int x=Mathf.Clamp(Mathf.FloorToInt(p.x/size),0,grid.columns-1), row=grid.rows-1-Mathf.Clamp(Mathf.FloorToInt(p.z/size),0,grid.rows-1);
                    (inside[row*grid.columns+x,g]??=new List<Transform>()).Add(item);
                }
            }
            var uses=new Dictionary<UnityEngine.Object,int>();
            foreach(var tile in grid.tiles) foreach(var asset in Assets(tile)) uses[asset]=uses.TryGetValue(asset,out int n)?n+1:1;

            var pieces=roads is Scene owner?new RoadPieces(grid,owner,folder,opened):null;

            for(int i=0;i<count;i++)
            {
                int x=i%grid.columns, row=i/grid.columns;
                ImportJob.Tell("split",(double)i/count);
                var terrain=grid.tiles[i];
                var corner=new Vector3(x*size,0,(grid.rows-1-row)*size);
                var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Additive);
                opened.Add(scene);
                var root=new GameObject($"Tile_{x}_{row}",typeof(StreamedTile)).GetComponent<StreamedTile>();
                SceneManager.MoveGameObjectToScene(root.gameObject,scene);
                root.transform.position=made.at+corner;
                var box=new Bounds(corner+terrain.terrainData.bounds.center,terrain.terrainData.bounds.size);

                terrain.transform.SetParent(null,true);
                SceneManager.MoveGameObjectToScene(terrain.gameObject,scene);
                terrain.transform.SetParent(root.transform,true);
                root.terrain=terrain;
                root.ground=terrain.GetComponent<TerrainCollider>();
                if(root.ground) root.ground.enabled=false;   // the streamer switches it on near the player
                var own=Assets(terrain).Where(a=>uses[a]==1).ToList();
                var content=new List<GameObject>();
                for(int g=0;g<groups.Count;g++)
                {
                    var items=inside[i,g];
                    if(items==null) continue;
                    foreach(var item in items) foreach(var r in item.GetComponentsInChildren<Renderer>())
                    {
                        var b=r.bounds; b.center-=made.at; box.Encapsulate(b);
                    }
                    var place=new GameObject(groups[g].name).transform;
                    SceneManager.MoveGameObjectToScene(place.gameObject,scene);
                    place.SetParent(root.transform,false);
                    // The roads of a country come joined, without splines.
                    bool joined=groups[g] && groups[g].name.StartsWith("YmirLand Roads") && !items.Any(t=>t.GetComponent<SplineContainer>());
                    if(items.All(t=>t.GetComponent<MeshFilter>() && (joined || t.GetComponent<SplineContainer>())))
                    {
                        var parts=Combine(items,root.transform,$"{folder}/Roads_{x}_{row}.asset",place);
                        own.AddRange(parts.Select(p=>(UnityEngine.Object)p.GetComponent<MeshFilter>().sharedMesh));
                        content.AddRange(parts);
                        if(joined || !options.keepSplines) continue;
                        foreach(var item in items) { UnityEngine.Object.DestroyImmediate(item.GetComponent<MeshRenderer>()); UnityEngine.Object.DestroyImmediate(item.GetComponent<MeshFilter>()); }
                    }
                    foreach(var item in items)
                    {
                        item.SetParent(null,true);
                        SceneManager.MoveGameObjectToScene(item.gameObject,scene);
                        item.SetParent(place,true);
                        content.Add(item.gameObject);
                    }
                    var solid=groups[g]?groups[g].GetComponent<CityColliders>():null;
                    if(solid)
                    {
                        var mine=place.GetComponentsInChildren<MeshCollider>(true);
                        var copy=place.gameObject.AddComponent<CityColliders>();
                        copy.radius=solid.radius; copy.margin=solid.margin; copy.useMainCamera=solid.useMainCamera;
                        copy.Set(mine,solid.Everywhere);
                    }
                }
                pieces?.Place(i,root,made.at,content,own,ref box,a=>uses.TryGetValue(a,out int n) && n==1);
                foreach(var item in content) item.SetActive(false);   // shown a few at a time
                root.content=content.ToArray(); root.own=own.ToArray();
                string path=$"{folder}/Tile_{x}_{row}.unity";
                if(!EditorSceneManager.SaveScene(scene,path)) throw new IOException("Could not save "+path);
                EditorSceneManager.CloseScene(scene,true);
                opened.Remove(scene);
                foreach(var mesh in own.OfType<Mesh>()) Resources.UnloadAsset(mesh);
                made.tiles[i]=new TerrainStreamer.Tile { scene=path, bounds=box, corner=corner };
            }
            pieces?.Close();
            return made;
        }

        static Vector3 Middle(Transform item)
        {
            var renderers=item.GetComponentsInChildren<Renderer>();
            if(renderers.Length==0) return item.position;
            var box=renderers[0].bounds;
            foreach(var r in renderers) box.Encapsulate(r.bounds);
            return box.center;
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
                item.transform.SetParent(place,false);
                item.GetComponent<MeshFilter>().sharedMesh=mesh;
                item.GetComponent<MeshRenderer>().sharedMaterial=kind.Key;
                made.Add(item);
            }
            AssetDatabase.SaveAssetIfDirty(file);
            return made;
        }

        /// <summary>A light mesh for every tile, all with one picture, so the horizon costs little.</summary>
        static Mesh[] Far(TerrainGrid grid,string folder,Options options,out Material material)
        {
            int count=grid.tiles.Length, columns=grid.columns, rows=grid.rows, resolution=grid.Samples;
            int n=Mathf.Min(options.farDetail>0?Mathf.ClosestPowerOfTwo(options.farDetail):count<=64?64:32,resolution-1), step=(resolution-1)/n;
            float size=grid.tiles[0].terrainData.size.x, cell=size/n;
            int wide=columns*n+1, deep=rows*n+1;
            var height=new float[deep,wide];   // the south first
            var error=new float[count];
            for(int i=0;i<count;i++)
            {
                ImportJob.Tell("horizon",.6*i/count);
                int x=i%columns, z=rows-1-i/columns;
                var data=grid.tiles[i].terrainData;
                var all=TileSamples.Read(data,resolution);
                for(int v=0;v<=n;v++) for(int u=0;u<=n;u++) height[z*n+v,x*n+u]=all[v*step,u*step]*data.size.y;
                for(int k=0;k<resolution-1;k++)
                {   // How far the light border strays from the real one, to close the gap between them.
                    int a=k/step; float f=(k%step)/(float)step;
                    void Side(float real,float from,float to) => error[i]=Mathf.Max(error[i],Mathf.Abs(real-Mathf.Lerp(from,to,f))*data.size.y);
                    Side(all[0,k],all[0,a*step],all[0,(a+1)*step]); Side(all[resolution-1,k],all[resolution-1,a*step],all[resolution-1,(a+1)*step]);
                    Side(all[k,0],all[a*step,0],all[(a+1)*step,0]); Side(all[k,resolution-1],all[a*step,resolution-1],all[(a+1)*step,resolution-1]);
                }
            }
            string path=folder+"/Horizon.asset";
            AssetDatabase.DeleteAsset(path);
            var file=ScriptableObject.CreateInstance<CityMeshes>();
            AssetDatabase.CreateAsset(file,path);
            var made=new Mesh[count];
            for(int i=0;i<count;i++)
            {
                int x=i%columns, z=rows-1-i/columns;
                var points=new List<Vector3>(); var normals=new List<Vector3>(); var uv=new List<Vector2>(); var triangles=new List<int>();
                void Point(int u,int v,float down)
                {
                    int gx=x*n+u, gz=z*n+v, w=Mathf.Max(0,gx-1), e=Mathf.Min(wide-1,gx+1), s=Mathf.Max(0,gz-1), t=Mathf.Min(deep-1,gz+1);
                    points.Add(new Vector3(u*cell,height[gz,gx]-down,v*cell));
                    normals.Add(new Vector3((height[gz,w]-height[gz,e])/((e-w)*cell),1,(height[s,gx]-height[t,gx])/((t-s)*cell)).normalized);
                    uv.Add(new Vector2(gx/(float)(wide-1),gz/(float)(deep-1)));
                }
                for(int v=0;v<=n;v++) for(int u=0;u<=n;u++) Point(u,v,0);
                for(int v=0;v<n;v++) for(int u=0;u<n;u++)
                {
                    int a=v*(n+1)+u, b=a+n+1;
                    triangles.AddRange(new[]{a,b,b+1,a,b+1,a+1});
                }
                float skirt=error[i]*1.5f+cell*.1f;
                void Skirt(Func<int,(int u,int v)> at)
                {
                    int first=points.Count;
                    for(int k=0;k<=n;k++) { var (u,v)=at(k); Point(u,v,skirt); }
                    for(int k=0;k<n;k++)
                    {
                        var (u,v)=at(k); var (p,q)=at(k+1);
                        int a=v*(n+1)+u, b=q*(n+1)+p;
                        triangles.AddRange(new[]{a,b,first+k+1,a,first+k+1,first+k});
                    }
                }
                Skirt(k=>(k,0)); Skirt(k=>(n,k)); Skirt(k=>(n-k,n)); Skirt(k=>(0,n-k));
                var mesh=new Mesh { name=$"Far_{x}_{i/columns}" };
                mesh.SetVertices(points); mesh.SetNormals(normals); mesh.SetUVs(0,uv); mesh.SetTriangles(triangles,0);
                mesh.UploadMeshData(true);   // no second copy in memory for scripts
                AssetDatabase.AddObjectToAsset(mesh,file);
                made[i]=mesh;
            }
            material=FarMaterial(FarPicture(grid,folder+"/Horizon.png",options.farPicture));
            AssetDatabase.AddObjectToAsset(material,file);
            AssetDatabase.SaveAssetIfDirty(file);
            return made;
        }

        static Material FarMaterial(Texture2D picture)
        {
            var pipeline=GraphicsSettings.currentRenderPipeline;
            var material=new Material(pipeline?pipeline.defaultMaterial:AssetDatabase.GetBuiltinExtraResource<Material>("Default-Material.mat")) { name="Horizon" };
            foreach(string name in new[]{"_BaseMap","_BaseColorMap","_MainTex"}) if(material.HasProperty(name)) material.SetTexture(name,picture);
            foreach(string name in new[]{"_BaseColor","_Color"}) if(material.HasProperty(name)) material.SetColor(name,Color.white);
            foreach(string name in new[]{"_Smoothness","_Glossiness","_Metallic"}) if(material.HasProperty(name)) material.SetFloat(name,0);
            return material;
        }

        /// <summary>The picture of the map over the whole grid, for the terrain shader. Null when a tile has none.</summary>
        internal static Texture2D GridPicture(TerrainGrid grid,string folder)
        {
            var known=AssetDatabase.LoadAssetAtPath<Texture2D>(folder+"/Picture.png");
            // A new import brings new pictures.
            if(known && !grid.tiles.Any(t=> { var layer=Ground.PictureOf(t); return layer && layer.diffuseTexture && File.GetLastWriteTimeUtc(AssetDatabase.GetAssetPath(layer.diffuseTexture))>File.GetLastWriteTimeUtc(folder+"/Picture.png"); })) return known;
            if(grid.tiles.Any(t=> { var layer=Ground.PictureOf(t); return !layer || !layer.diffuseTexture; })) return null;
            int side=Ground.PictureOf(grid.tiles[0]).diffuseTexture.width*Mathf.NextPowerOfTwo(Mathf.Max(grid.columns,grid.rows));
            return FarPicture(grid,folder+"/Picture.png",Mathf.Min(side,8192));
        }

        /// <summary>The pictures of all the tiles in one. A tile without a picture gets the mean colours of its layers.</summary>
        static Texture2D FarPicture(TerrainGrid grid,string path,int side)
        {
            int cells=Mathf.Max(grid.columns,grid.rows), part=Mathf.Max(8,Mathf.ClosestPowerOfTwo(side)/Mathf.NextPowerOfTwo(cells));
            int w=part*grid.columns, h=part*grid.rows;
            var all=new Texture2D(w,h,TextureFormat.RGB24,false);
            var target=RenderTexture.GetTemporary(part,part,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
            var before=RenderTexture.active;
            var means=new Dictionary<Texture,Color>();
            try
            {
                for(int i=0;i<grid.tiles.Length;i++)
                {
                    int x=i%grid.columns*part, y=(grid.rows-1-i/grid.columns)*part;
                    var layer=Ground.PictureOf(grid.tiles[i]);
                    if(layer && layer.diffuseTexture)
                    {
                        Graphics.Blit(layer.diffuseTexture,target);
                        RenderTexture.active=target;
                        all.ReadPixels(new Rect(0,0,part,part),x,y,false);
                        continue;
                    }
                    var data=grid.tiles[i].terrainData;
                    var layers=data.terrainLayers;
                    var colours=layers.Select(l=>l && l.diffuseTexture?Mean(l.diffuseTexture,means)*(Color)l.diffuseRemapMax:Color.grey).ToArray();
                    if(layers.Length==0) colours=new[]{Color.grey};
                    int m=data.alphamapResolution;
                    var maps=layers.Length>0?data.GetAlphamaps(0,0,m,m):null;
                    for(int v=0;v<part;v++) for(int u=0;u<part;u++)
                    {
                        var c=Color.clear;
                        if(maps==null) c=colours[0];
                        else for(int k=0;k<colours.Length;k++) c+=colours[k]*maps[v*m/part,u*m/part,k];
                        all.SetPixel(x+u,y+v,c);
                    }
                }
                File.WriteAllBytes(path,all.EncodeToPNG());
                AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
                var importer=(TextureImporter)AssetImporter.GetAtPath(path);
                importer.wrapMode=TextureWrapMode.Clamp; importer.maxTextureSize=8192; importer.anisoLevel=4; importer.alphaSource=TextureImporterAlphaSource.None;
                importer.SaveAndReimport();
                return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
            }
            finally
            {
                RenderTexture.active=before;
                RenderTexture.ReleaseTemporary(target);
                UnityEngine.Object.DestroyImmediate(all);
            }
        }

        static Color Mean(Texture2D picture,Dictionary<Texture,Color> known)
        {
            if(known.TryGetValue(picture,out var mean)) return mean;
            var one=RenderTexture.GetTemporary(8,8,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
            var before=RenderTexture.active;
            Graphics.Blit(picture,one);
            RenderTexture.active=one;
            var read=new Texture2D(8,8,TextureFormat.RGB24,false);
            read.ReadPixels(new Rect(0,0,8,8),0,0,false);
            RenderTexture.active=before;
            RenderTexture.ReleaseTemporary(one);
            mean=Color.clear;
            foreach(var c in read.GetPixels()) mean+=c/64;
            UnityEngine.Object.DestroyImmediate(read);
            return known[picture]=mean;
        }
    }
}
