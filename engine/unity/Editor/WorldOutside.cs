using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace YmirLand.Editor
{
    /// <summary>Scenery that stands on a terrain grid without being part of it. It would stay in the main scene, loaded all the
    /// time, while its ground comes and goes.</summary>
    public static class WorldOutside
    {
        // What moves, sees, lights or runs the game is no scenery.
        static bool Scenery(GameObject item) => item.activeInHierarchy && item.GetComponentInChildren<Renderer>() && !item.GetComponentInChildren<TerrainStreamer>(true) && !item.GetComponentInChildren<TerrainGrid>(true) && !item.GetComponentInChildren<Terrain>(true)
            && !item.GetComponentInChildren<Camera>(true) && !item.GetComponentInChildren<Rigidbody>(true) && !item.GetComponentInChildren<CharacterController>(true) && !item.GetComponentInChildren<PhysicsFocus>(true) && !item.GetComponentInChildren<Canvas>(true)
            && !item.GetComponentsInChildren<Light>(true).Any(l=>l.type==LightType.Directional) && (item.hideFlags&(HideFlags.DontSaveInEditor|HideFlags.HideInHierarchy))==0;

        /// <summary>Objects at the top of the open scenes that stand over the open tiles of a grid. Roads of Arcade Road Builder have a way of their own and are left out.</summary>
        public static List<GameObject> Of(TerrainGrid grid)
        {
            var found=new List<GameObject>(); var world=StreamedWorld.Of(grid);
            var scenes=new HashSet<Scene> { grid.gameObject.scene }; if(world) scenes.Add(world.gameObject.scene);
            float size=grid.tiles.First(t=>t).terrainData.size.x;
            foreach(var scene in scenes)
            {
                var roads=CityImporter.ArcadeNetworks(scene);
                foreach(var item in scene.GetRootGameObjects())
                {
                    if(item==grid.gameObject || roads.Any(r=>r.transform.IsChildOf(item.transform)) || !Scenery(item)) continue;
                    var p=WorldItems.Box(item.transform).center-grid.transform.position; int x=Mathf.FloorToInt(p.x/size), row=grid.rows-1-Mathf.FloorToInt(p.z/size);
                    if(grid.At(x,row)) found.Add(item);
                }
            }
            return found;
        }

        /// <summary>Puts objects under the grid, where they are, so they go to the tile below them. Undo works while the scene is open.</summary>
        public static void Bring(TerrainGrid grid,IEnumerable<GameObject> items)
        {
            Undo.IncrementCurrentGroup(); int group=Undo.GetCurrentGroup();
            foreach(var item in items.Where(i=>i))
            {
                var from=item.scene;
                if(from!=grid.gameObject.scene) { Moved.instance.items.Add(item); Undo.MoveGameObjectToScene(item,grid.gameObject.scene,"Bring into the world"); EditorSceneManager.MarkSceneDirty(from); }
                Undo.SetTransformParent(item.transform,grid.transform,"Bring into the world");
            }
            EditorSceneManager.MarkSceneDirty(grid.gameObject.scene);
            Undo.SetCurrentGroupName("Bring into the world"); Undo.CollapseUndoOperations(group);
        }

        /// <summary>Objects that came from the main scene and are in no file of the editable world yet. It outlives a reload of scripts.</summary>
        sealed class Moved : ScriptableSingleton<Moved> { public List<GameObject> items=new List<GameObject>(); }

        [InitializeOnLoadMethod] static void Watch() => EditorSceneManager.sceneSaved+=scene=>Moved.instance.items.RemoveAll(i=>!i || i.scene==scene);

        internal static List<GameObject> Brought(Scene world) => Moved.instance.items.Where(i=>i && i.scene==world).ToList();

        /// <summary>The user did not save the editable world: what was brought into it goes back to the main scene, or it would be in neither.</summary>
        internal static void Return(Scene world,Scene main)
        {
            foreach(var item in Brought(world)) { item.transform.SetParent(null,true); SceneManager.MoveGameObjectToScene(item,main); EditorSceneManager.MarkSceneDirty(main); }
            Moved.instance.items.RemoveAll(i=>!i || i.scene==main);
        }

        /// <summary>Things that reach over more than a tile, with their size in metres. They stay in one piece and load with the tile below their middle.
        /// A long road is no news, so imported roads are left out.</summary>
        public static List<(GameObject item,float size)> Large(TerrainGrid grid)
        {
            float tile=grid.tiles.First(t=>t).terrainData.size.x; var known=StreamedWorld.FolderOf(grid.gameObject.scene) is string folder && StreamedWorld.FileOf(folder) is WorldFile file && file?file.folders:new List<string>();
            var roads=grid.transform.Find(WorldImport.Roads);
            return WorldItems.Of(grid.transform,known).Where(i=>!roads || !i.it.IsChildOf(roads)).Select(i=> { var box=WorldItems.Box(i.it).size; return (i.it.gameObject,Mathf.Max(box.x,box.z)); }).Where(i=>i.Item2>tile).ToList();
        }
    }
}
