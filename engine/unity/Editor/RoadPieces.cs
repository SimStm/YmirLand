using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace YmirLand.Editor
{
    /// <summary>The finished roads of Arcade Road Builder for the tiles of a streamed terrain. They wait in a scene of their
    /// own, with their meshes already saved and out of the memory, until their tile is made.</summary>
    sealed class RoadPieces
    {
        /// <summary>Metres around the players where these roads are solid.</summary>
        const float Solid=300;
        const string Waiting="/Arcade_waiting.unity";

        sealed class Stock { public readonly List<GameObject> cells=new List<GameObject>(); public Bounds? box; }

        readonly Stock[] tiles;
        readonly List<Scene> opened;
        readonly Scene waiting;
        readonly string folder; readonly WorldFile file;
        readonly Dictionary<Object,Object> copies=new Dictionary<Object,Object>();
        readonly Dictionary<string,Object> known=new Dictionary<string,Object>();
        CityMeshes shared;
        int files;

        readonly SortedSet<int> due; readonly HashSet<int> cleaned=new HashSet<int>();

        /// <param name="due">Tiles that need their roads again. Tiles that a changed part of the map reaches are added. Null: all of them.</param>
        public RoadPieces(int columns,int rows,float size,Vector3 corner,Scene home,GameObject network,WorldFile file,SortedSet<int> due,string folder,List<Scene> opened)
        {
            this.folder=folder; this.opened=opened; this.due=due; this.file=file; tiles=new Stock[columns*rows];
            // The roads of these tiles go away before the tiles are made again. Stopped in between, they have to count as older.
            StreamedWorld.Begun(file,due!=null?due:(ICollection<int>)Enumerable.Range(0,tiles.Length).ToArray());
            if(due==null) foreach(string guid in AssetDatabase.FindAssets("t:CityMeshes",new[]{folder}))
            {   // of an earlier split
                string old=AssetDatabase.GUIDToAssetPath(guid);
                if(System.IO.Path.GetFileName(old).StartsWith("Arcade_")) AssetDatabase.DeleteAsset(old);
            }
            else
            {   // The other tiles go on with the materials there are.
                shared=AssetDatabase.LoadAssetAtPath<CityMeshes>(folder+"/Arcade_shared.asset");
                if(shared) foreach(var material in AssetDatabase.LoadAllAssetsAtPath(folder+"/Arcade_shared.asset").OfType<Material>()) known[EditorJsonUtility.ToJson(material)]=material;
            }
            waiting=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Additive);
            opened.Add(waiting);
            // Unity makes no other scene beside one without a file.
            if(!EditorSceneManager.SaveScene(waiting,folder+Waiting)) throw new System.IO.IOException("Could not save "+folder+Waiting);
            var active=SceneManager.GetActiveScene();
            SceneManager.SetActiveScene(waiting);   // new objects go here, and not to a scene of the user
            int TileOf(Vector3 at)
            {
                int x=Mathf.Clamp(Mathf.FloorToInt((at.x-corner.x)/size),0,columns-1), z=Mathf.Clamp(Mathf.FloorToInt((at.z-corner.z)/size),0,rows-1);
                return (rows-1-z)*columns+x;
            }
            try
            {
                file.parts=file.parts.Where(_=>!network).ToList();
                if(network) CityImporter.ArcadePieces(home,network,TileOf,(tile,roads)=> { ImportJob.Tell("pieces",(double)Mathf.Min(files,tiles.Length)/tiles.Length); Keep(tile,roads); });
                else Parts(home,file,TileOf);
            }
            finally { if(active.IsValid() && active.isLoaded) SceneManager.SetActiveScene(active); }
            StreamedWorld.Save(file);
            if(due!=null) foreach(int tile in due) Clean(tile);
            if(shared) { EditorUtility.SetDirty(shared); AssetDatabase.SaveAssetIfDirty(shared); }
        }

        void Parts(Scene home,WorldFile file,System.Func<Vector3,int> tileOf)
        {
            if(!CityImporter.ArcadeComplete(home)) throw new System.IO.InvalidDataException("Arcade Road Builder: finish the import in parts first.");
            var all=CityImporter.ArcadeParts(home);
            foreach(string path in all) if(SceneManager.GetSceneByPath(path).isDirty) throw new System.IO.InvalidDataException("Save "+path+" first.");
            var before=file.parts.ToDictionary(p=>p.guid); var parts=new List<WorldFile.Part>();
            WorldFile.Part Old(string path) => before.TryGetValue(AssetDatabase.AssetPathToGUID(path),out var part)?part:null;
            bool Changed(string path) => due==null || Old(path)==null || AssetDatabase.GetAssetDependencyHash(path).ToString()!=Old(path).hash;
            // Where the roads of a changed part were is behind too, and where they are now. Only then it is known which other parts are needed.
            if(due!=null) foreach(string path in all) if(Changed(path) && Old(path)!=null) due.UnionWith(Old(path).tiles);
            int done=0;
            foreach(string path in all.OrderBy(p=>Changed(p)?0:1).ToArray())
            {
                bool changed=Changed(path); ImportJob.Tell("pieces",(double)done++/all.Length);
                if(!changed && !Old(path).tiles.Any(due.Contains)) { parts.Add(Old(path)); continue; }
                string hash=AssetDatabase.GetAssetDependencyHash(path).ToString(); var reached=new SortedSet<int>();
                var scene=SceneManager.GetSceneByPath(path); bool open=scene.isLoaded;
                if(!open) { scene=EditorSceneManager.OpenScene(path,OpenSceneMode.Additive); opened.Add(scene); }
                foreach(var network in CityImporter.ArcadeNetworks(scene))
                    CityImporter.ArcadePieces(home,network,tileOf,(tile,roads)=> { reached.Add(tile); if(changed) due?.Add(tile); if(due==null || due.Contains(tile)) Keep(tile,roads); });
                if(!open) Leave(scene);
                parts.Add(new WorldFile.Part { guid=AssetDatabase.AssetPathToGUID(path), hash=hash, tiles=reached.ToArray() });
            }
            file.parts=parts;
        }

        /// <summary>Closes a part and lets go of its meshes. A search for everything unused would also take what was only just made.</summary>
        void Leave(Scene scene)
        {
            string mine=System.IO.Path.ChangeExtension(scene.path,null)+" "; var used=new HashSet<Mesh>();
            foreach(var root in scene.GetRootGameObjects())
            {
                foreach(var filter in root.GetComponentsInChildren<MeshFilter>(true)) used.Add(filter.sharedMesh);
                foreach(var body in root.GetComponentsInChildren<MeshCollider>(true)) used.Add(body.sharedMesh);
            }
            opened.Remove(scene); EditorSceneManager.CloseScene(scene,true);
            foreach(var mesh in used) if(mesh && AssetDatabase.GetAssetPath(mesh).StartsWith(mine)) Resources.UnloadAsset(mesh);
        }

        /// <summary>The roads that a tile had before go away, once.</summary>
        void Clean(int tile)
        {
            if(due==null || !cleaned.Add(tile)) return;
            StreamedWorld.Begun(file,new[]{tile});   // it may have joined the others only now
            foreach(string old in System.IO.Directory.GetFiles(folder,$"Arcade_{tile}_*.asset")) AssetDatabase.DeleteAsset(old.Replace('\\','/'));
        }

        void Keep(int tile,GameObject roads)
        {
            Clean(tile);
            var stock=tiles[tile]??=new Stock();
            foreach(var renderer in roads.GetComponentsInChildren<Renderer>())
            {
                if(stock.box==null) stock.box=renderer.bounds;
                else { var box=stock.box.Value; box.Encapsulate(renderer.bounds); stock.box=box; }
            }
            // A tile moves to its place when it loads, which joined static meshes cannot do.
            foreach(var part in roads.GetComponentsInChildren<Transform>(true))
                GameObjectUtility.SetStaticEditorFlags(part.gameObject,GameObjectUtility.GetStaticEditorFlags(part.gameObject)&~StaticEditorFlags.BatchingStatic);

            CityMeshes file=null;
            var meshes=new List<Mesh>();
            foreach(var mesh in roads.GetComponentsInChildren<MeshFilter>(true).Select(f=>f.sharedMesh).Concat(roads.GetComponentsInChildren<MeshCollider>(true).Select(c=>c.sharedMesh)).Distinct())
            {
                if(!mesh || mesh.isReadable || EditorUtility.IsPersistent(mesh)) continue;   // a readable one still belongs to the network
                if(!file) { file=ScriptableObject.CreateInstance<CityMeshes>(); AssetDatabase.CreateAsset(file,$"{folder}/Arcade_{tile}_{files++}.asset"); }
                AssetDatabase.AddObjectToAsset(mesh,file); meshes.Add(mesh);
            }
            if(file) AssetDatabase.SaveAssetIfDirty(file);
            foreach(var part in roads.GetComponentsInChildren<Component>(true)) if(part && !(part is Transform)) Swap(part);

            foreach(Transform cell in roads.transform.Cast<Transform>().ToArray())
            {
                cell.gameObject.SetActive(false);
                cell.SetParent(null,true);
                stock.cells.Add(cell.gameObject);
            }
            foreach(var mesh in meshes) Resources.UnloadAsset(mesh);
        }

        /// <summary>Materials and meshes that live in the scene of the network stay there. The tiles share one saved copy.</summary>
        void Swap(Object part)
        {
            var data=new SerializedObject(part); var item=data.GetIterator(); bool changed=false;
            while(item.Next(true))
            {
                if(item.propertyType!=SerializedPropertyType.ObjectReference) continue;
                var from=item.objectReferenceValue;
                if(!(from is Mesh || from is Material || from is Texture) || EditorUtility.IsPersistent(from)) continue;
                item.objectReferenceValue=Copy(from); changed=true;
            }
            if(changed) data.ApplyModifiedPropertiesWithoutUndo();
        }

        Object Copy(Object from)
        {
            if(copies.TryGetValue(from,out var copy)) return copy;
            // The parts of a map each have their own, all the same.
            string text=from is Material ? EditorJsonUtility.ToJson(from) : null;
            if(text!=null && known.TryGetValue(text,out copy)) return copies[from]=copy;
            if(!shared) { shared=ScriptableObject.CreateInstance<CityMeshes>(); AssetDatabase.CreateAsset(shared,folder+"/Arcade_shared.asset"); }
            copy=Object.Instantiate(from); copy.name=from.name; copy.hideFlags=HideFlags.None;
            AssetDatabase.AddObjectToAsset(copy,shared);
            if(copy is Material) Swap(copy);   // its pictures
            if(text!=null) known[text]=copy;
            return copies[from]=copy;
        }

        /// <summary>Puts the roads of a tile into its scene.</summary>
        public void Place(int tile,StreamedTile root,Vector3 corner,List<GameObject> content,List<Object> own,ref Bounds box,System.Predicate<Object> leaves)
        {
            var stock=tiles[tile];
            if(stock==null) return;
            var place=new GameObject("Arcade Roads").transform;
            SceneManager.MoveGameObjectToScene(place.gameObject,root.gameObject.scene);
            place.SetParent(root.transform,false);
            foreach(var cell in stock.cells)
            {
                SceneManager.MoveGameObjectToScene(cell,root.gameObject.scene);
                cell.transform.SetParent(place,true);
            }
            var solid=place.GetComponentsInChildren<MeshCollider>(true).Where(c=>c.sharedMesh && c.transform.rotation==Quaternion.identity).ToArray();
            if(solid.Length>0)
            {
                var near=place.gameObject.AddComponent<CityColliders>();
                near.radius=Solid; near.Set(solid,false);
            }
            if(stock.box is Bounds area) { area.center-=corner; box.Encapsulate(area); }
            content.AddRange(stock.cells);
            own.AddRange(place.GetComponentsInChildren<MeshFilter>(true).Select(f=>f.sharedMesh).Concat(place.GetComponentsInChildren<MeshCollider>(true).Select(c=>c.sharedMesh))
                .Where(m=>m && AssetDatabase.GetAssetPath(m).StartsWith($"{folder}/Arcade_{tile}_")).Distinct());
            // The ground beside a road shows the picture of a tile, this one or the next. Such a material has to leave the
            // memory with that picture: one that stays would be black when the tile comes back.
            foreach(var material in place.GetComponentsInChildren<Renderer>(true).SelectMany(r=>r.sharedMaterials).Where(m=>m).Distinct())
            {
                var pictures=material.GetTexturePropertyNameIDs().Select(material.GetTexture).Where(t=>t && leaves(t)).ToArray();
                if(pictures.Length==0) continue;
                own.Add(material); foreach(var picture in pictures) if(!own.Contains(picture)) own.Add(picture);
            }
        }

        public void Close() { opened.Remove(waiting); EditorSceneManager.CloseScene(waiting,true); AssetDatabase.DeleteAsset(folder+Waiting); }
    }
}
