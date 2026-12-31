using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace YmirLand.Editor
{
    /// <summary>What stands on a terrain grid, and the folders it is in. A folder is an object that only keeps others in
    /// order: every tile gets one like it, with its share of what is inside. Everything else stays in one piece, with all its children.</summary>
    static class WorldItems
    {
        /// <summary>Metres across. An object without components whose children are this close together is a thing made of parts, not a folder.</summary>
        const float Thing=64;
        /// <summary>Folders in the scene of a tile start with this, to tell them from things.</summary>
        internal const string Mark="/";

        internal struct Item { public Transform it, folder; }

        static bool Bare(Transform t) => t.GetComponents<Component>().All(c=>c && (c.GetType()==typeof(Transform) || c is CityColliders));

        static bool IsFolder(Transform t,Transform grid,ICollection<string> known)
        {
            if(PrefabUtility.IsPartOfPrefabInstance(t.gameObject) || !Bare(t)) return false;
            if(known.Count>0 && known.Contains(PathOf(t,grid))) return true;
            return t.childCount>0 && (t.parent==grid || t.GetComponent<CityColliders>() || Across(t)>Thing);
        }

        static float Across(Transform t)
        {
            var box=Box(t.GetChild(0));
            foreach(Transform child in t) box.Encapsulate(Box(child));
            return Mathf.Max(box.size.x,box.size.z);
        }

        /// <summary>Things under a grid in their order, with the folder each is in. The terrains are left out.</summary>
        public static List<Item> Of(Transform grid,ICollection<string> known,List<Transform> folders=null)
        {
            var found=new List<Item>();
            void Look(Transform folder)
            {
                foreach(Transform child in folder)
                {
                    if(folder==grid && child.GetComponent<Terrain>()) continue;
                    if(IsFolder(child,grid,known)) { folders?.Add(child); Look(child); } else found.Add(new Item{it=child,folder=folder});
                }
            }
            Look(grid);
            return found;
        }

        /// <summary>The name of a folder, with a number when it has a sister of the same name.</summary>
        static string Key(Transform folder)
        {
            int before=0;
            if(folder.parent) foreach(Transform sister in folder.parent) { if(sister==folder) break; if(sister.name==folder.name && Bare(sister)) before++; }
            return before==0?folder.name:folder.name+" #"+(before+1);
        }

        public static string PathOf(Transform folder,Transform grid) => folder.parent==grid || !folder.parent?Key(folder):PathOf(folder.parent,grid)+"\n"+Key(folder);

        public static Bounds Box(Transform item)
        {
            var renderers=item.GetComponentsInChildren<Renderer>();
            if(renderers.Length==0) return new Bounds(item.position,Vector3.zero);
            var box=renderers[0].bounds;
            foreach(var r in renderers) box.Encapsulate(r.bounds);
            return box;
        }

        public static void Same(GameObject from,GameObject to)
        {
            to.layer=from.layer; to.tag=from.tag; GameObjectUtility.SetStaticEditorFlags(to,GameObjectUtility.GetStaticEditorFlags(from)); to.SetActive(from.activeSelf);
        }

        /// <summary>Makes CityColliders cover the buildings that are under a folder now.</summary>
        public static void Solid(CityColliders on) { if(on) on.Set(on.GetComponentsInChildren<MeshCollider>(true).Where(c=>c.sharedMesh).ToArray(),on.Everywhere); }

        /// <summary>Moves the open tiles of a grid out of it, each with what stands on it, under a root of its own at the place of
        /// the grid. The grid and its folders stay, empty.</summary>
        public static GameObject[] Sort(TerrainGrid grid,ICollection<string> known,List<string> folders)
        {
            int count=grid.tiles.Length; float size=grid.tiles.First(t=>t).terrainData.size.x; var at=grid.transform.position;
            var roots=new GameObject[count]; var places=new List<Transform>(); var items=Of(grid.transform,known,places);
            // Paths first: they count sisters, and moving things would change that.
            var paths=places.ToDictionary(f=>f,f=>PathOf(f,grid.transform)); folders.AddRange(paths.Values);
            var keys=places.ToDictionary(f=>f,Key);
            var tiles=items.Select(item=>
            {
                var p=Box(item.it).center-at;
                int x=Mathf.Clamp(Mathf.FloorToInt(p.x/size),0,grid.columns-1), row=grid.rows-1-Mathf.Clamp(Mathf.FloorToInt(p.z/size),0,grid.rows-1), tile=row*grid.columns+x;
                if(grid.tiles[tile]) return tile;
                // It stands on a tile that is closed. The nearest open one keeps it until the whole world is open.
                float Away(int i) { float dx=Mathf.Max(i%grid.columns*size-p.x,0,p.x-(i%grid.columns+1)*size), south=(grid.rows-1-i/grid.columns)*size, dz=Mathf.Max(south-p.z,0,p.z-south-size); return dx*dx+dz*dz; }
                return Enumerable.Range(0,count).Where(i=>grid.tiles[i]).OrderBy(Away).First();
            }).ToArray();
            for(int i=0;i<count;i++)
            {
                if(!grid.tiles[i]) continue;
                roots[i]=new GameObject($"Edit_{i%grid.columns}_{i/grid.columns}");
                SceneManager.MoveGameObjectToScene(roots[i],grid.gameObject.scene);
                roots[i].transform.position=at;
                grid.tiles[i].transform.SetParent(roots[i].transform,false); grid.tiles[i]=null;
            }
            var made=new Dictionary<(int,Transform),Transform>();
            Transform Place(int tile,Transform folder)
            {
                if(folder==grid.transform) return roots[tile].transform;
                if(made.TryGetValue((tile,folder),out var place)) return place;
                place=Copy(folder,Place(tile,folder.parent),Mark+keys[folder]);
                return made[(tile,folder)]=place;
            }
            for(int k=0;k<items.Count;k++) items[k].it.SetParent(Place(tiles[k],items[k].folder),false);
            foreach(var place in made.Values) Solid(place.GetComponent<CityColliders>());
            foreach(var folder in places) Solid(folder.GetComponent<CityColliders>());
            return roots;
        }

        static Transform Copy(Transform folder,Transform parent,string name)
        {
            var place=new GameObject(name).transform; place.SetParent(parent,false);
            place.localPosition=folder.localPosition; place.localRotation=folder.localRotation; place.localScale=folder.localScale;
            Same(folder.gameObject,place.gameObject);
            if(folder.GetComponent<CityColliders>() is CityColliders solid && solid) Follow(solid,place.gameObject.AddComponent<CityColliders>());
            return place;
        }

        public static void Follow(CityColliders from,CityColliders to) { to.radius=from.radius; to.margin=from.margin; to.useMainCamera=from.useMainCamera; to.Set(new MeshCollider[0],from.Everywhere); }

        /// <summary>The way back: puts what is under the root of a tile into the grid.</summary>
        public static void Join(TerrainGrid grid,int tile,GameObject root)
        {
            void Take(Transform from,Transform to)
            {
                foreach(var child in from.Cast<Transform>().ToArray())
                {
                    if(from==root.transform && child.GetComponent<Terrain>() is Terrain ground && ground) { grid.tiles[tile]=ground; child.SetParent(to,false); continue; }
                    if(!child.name.StartsWith(Mark) || !Bare(child)) { child.SetParent(to,false); continue; }
                    string key=child.name.Substring(Mark.Length);
                    var folder=to.Cast<Transform>().FirstOrDefault(t=>Bare(t) && t.name.Length<=key.Length && key.StartsWith(t.name) && Key(t)==key);
                    if(!folder) folder=Copy(child,to,key);
                    Take(child,folder);
                }
            }
            Take(root.transform,grid.transform);
            Object.DestroyImmediate(root);
        }
    }
}
