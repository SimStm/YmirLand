using System.IO;
using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using YmirLand.Editor;

namespace YmirLand.Tests
{
    /// <summary>Some tiles of a split world open for editing while the others stay closed, and objects of the user in folders of their own.</summary>
    public class WorldAreaTests
    {
        const string City="YmirLand City";
        SmallWorld small;

        [SetUp] public void Make() => small=new SmallWorld("area");
        [TearDown] public void Clean() { ImportJob.Stop=null; StreamedWorld.Ask=ask; small.Dispose(); }
        readonly System.Func<Scene[],bool> ask=StreamedWorld.Ask;

        TerrainGrid Whole()
        {
            SmallWorld.Save(); var result=new WorldImport.Result();
            WorldImport.Run(new WorldImport.Options{from=WorldImport.Look(small.terrain),roads=RoadChoice.Simple,buildings=BuildingChoice.Simple},result);
            return result.grid;
        }

        static TerrainStreamer Split(TerrainGrid grid) { var world=Streaming.Build(grid); EditorSceneManager.SaveScene(SceneManager.GetActiveScene()); return world; }

        static T In<T>(TerrainStreamer world,int tile,System.Func<StreamedTile,T> look)
        {
            var scene=EditorSceneManager.OpenScene(world.tiles[tile].scene,OpenSceneMode.Additive);
            try { return look(scene.GetRootGameObjects().Single().GetComponent<StreamedTile>()); } finally { EditorSceneManager.CloseScene(scene,true); }
        }

        static string[] Houses(TerrainStreamer world,int tile) => In(world,tile,root=>root.transform.Find(City)?root.transform.Find(City).Cast<Transform>().Select(t=>t.name).ToArray():new string[0]);
        static float[] Edge(TerrainData data,bool west) { int n=data.heightmapResolution; var line=data.GetHeights(west?0:n-1,0,1,n); return Enumerable.Range(0,n).Select(k=>line[k,0]).ToArray(); }
        static string Written(TerrainStreamer world,int tile) => AssetDatabase.GetAssetDependencyHash(world.tiles[tile].scene).ToString();

        [Test] public void SomeTilesOpenAlone()
        {
            var world=Split(Whole()); string far=Written(world,3); string[] before=Enumerable.Range(0,4).SelectMany(i=>Houses(world,i)).OrderBy(n=>n).ToArray(); Assert.AreEqual(4,before.Length);
            Assert.IsFalse(File.Exists(world.folder+"/Source.unity"),"nothing is being edited");

            var grid=StreamedWorld.Edit(world,new[]{0});
            Assert.AreEqual(4,grid.tiles.Length); Assert.IsTrue(grid.tiles[0]); Assert.IsTrue(grid.tiles.Skip(1).All(t=>!t)); CollectionAssert.AreEqual(new[]{0},StreamedWorld.Editing(world));
            Assert.AreEqual(1,Object.FindObjectsByType<Terrain>(FindObjectsSortMode.None).Length); Assert.AreEqual(1,grid.transform.Find(City).childCount);
            Assert.IsTrue(SceneVisibilityManager.instance.IsHidden(world.tiles[0].far.gameObject)); Assert.IsFalse(SceneVisibilityManager.instance.IsHidden(world.tiles[1].far.gameObject),"what is closed stays in sight");
            Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world));
            // Tools for the whole ground say so, instead of working on half of it.
            Assert.Throws<InvalidDataException>(()=>GridHeights.Move(grid,new[]{0},5,0));

            // The ground goes up to the border, and a house moves out over the tile that is closed.
            var data=grid.tiles[0].terrainData; int n=data.heightmapResolution; var hill=data.GetHeights(n-9,0,9,n); for(int z=0;z<n;z++) for(int x=0;x<9;x++) hill[z,x]+=.02f*x/8; data.SetHeights(n-9,0,hill); EditorUtility.SetDirty(data);
            var house=grid.transform.Find(City).GetChild(0); string name=house.name; house.position+=new Vector3(400,0,0); EditorSceneManager.MarkSceneDirty(grid.gameObject.scene);
            StreamedWorld.Update(world);
            Assert.AreEqual(1,SceneManager.sceneCount); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world)); Assert.IsFalse(File.Exists(world.folder+"/Source.unity"));
            Assert.AreEqual(far,Written(world,3),"tiles that were not open are not made again");
            var east=In(world,1,r=>Edge(r.terrain.terrainData,true)); var west=In(world,0,r=>Edge(r.terrain.terrainData,false));
            for(int k=0;k<n;k++) Assert.AreEqual(west[k],east[k],1e-4f,"a crack at "+k);
            CollectionAssert.AreEqual(Far(world,0,false),Far(world,1,true),"the light mesh of the closed tile follows too");
            CollectionAssert.Contains(Houses(world,0),name,"the open tile keeps it until the whole world is open"); Assert.Greater(world.tiles[0].bounds.max.x,600,"and is seen from there");
            CollectionAssert.AreEqual(before,Enumerable.Range(0,4).SelectMany(i=>Houses(world,i)).OrderBy(h=>h).ToArray());

            // The whole world again: everything is there once, in its folder.
            grid=StreamedWorld.Edit(world);
            Assert.IsTrue(grid.tiles.All(t=>t)); Assert.IsTrue(grid.transform.Cast<Transform>().GroupBy(t=>t.name).All(g=>g.Count()==1)); Assert.AreEqual(4,grid.transform.Find(City).childCount);
            Assert.AreEqual(4,grid.transform.Find(City).GetComponent<CityColliders>().Count);
            StreamedWorld.Update(world); CollectionAssert.Contains(Houses(world,1),name,"now it goes to the tile below it");
        }

        [Test] public void ChangesWaitWhileOtherTilesAreOpen()
        {
            var world=Split(Whole()); var grid=StreamedWorld.Edit(world,new[]{0});
            var house=grid.transform.Find(City).GetChild(0); string name=house.name; house.position+=new Vector3(10,0,0); float x=house.position.x; EditorSceneManager.MarkSceneDirty(grid.gameObject.scene);
            StreamedWorld.Close(world); Assert.AreEqual(TilesAre.Older,StreamedWorld.State(world)); CollectionAssert.AreEqual(new[]{0},StreamedWorld.Editing(world));

            grid=StreamedWorld.Edit(world,new[]{3}); CollectionAssert.AreEqual(new[]{3},StreamedWorld.Editing(world)); Assert.AreEqual(TilesAre.Older,StreamedWorld.State(world),"the first one still waits");
            StreamedWorld.Close(world); Assert.IsFalse(File.Exists(world.folder+"/Source.unity"),"looking leaves nothing behind"); CollectionAssert.AreEqual(new[]{0},Streaming.Due(world).ToArray());
            StreamedWorld.Update(world); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world));
            Assert.AreEqual(x,In(world,0,r=>r.transform.Find(City).Find(name).position.x),.001f);
        }

        [Test] public void AWorldInOneSceneIsTakenApartWithACopy()
        {
            var world=Split(Whole()); StreamedWorld.Edit(world); EditorSceneManager.CloseScene(SceneManager.GetSceneByPath(world.folder+"/Source.unity"),true);
            foreach(string file in Directory.GetFiles(world.folder,"Edit*.unity")) AssetDatabase.DeleteAsset(file.Replace('\\','/'));
            AssetDatabase.DeleteAsset(world.folder+"/World.asset");   // as version 1.2.1 leaves it
            Assert.IsTrue(StreamedWorld.CanEdit(world)); Assert.AreEqual(TilesAre.Unknown,StreamedWorld.State(world));

            var grid=StreamedWorld.Edit(world,new[]{2}); Assert.IsTrue(grid.tiles[2]); Assert.AreEqual(1,Object.FindObjectsByType<Terrain>(FindObjectsSortMode.None).Length);
            Assert.IsTrue(File.Exists(world.folder+"/Source before tiles.unity"),"the scene it was in stays as a copy");
            StreamedWorld.Update(world); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world)); Assert.AreEqual(4,Enumerable.Range(0,4).Sum(i=>Houses(world,i).Length));
        }

        [Test] public void ThingsThatPointAcrossTilesStayTogether()
        {
            var grid=Whole(); var city=grid.transform.Find(City); var joint=city.GetChild(0).gameObject.AddComponent<FixedJoint>(); joint.connectedBody=city.GetChild(3).gameObject.AddComponent<Rigidbody>();
            UnityEngine.TestTools.LogAssert.ignoreFailingMessages=true;   // Unity warns about it too
            var world=Split(grid); Assert.IsTrue(File.Exists(world.folder+"/Source.unity")); Assert.IsEmpty(Directory.GetFiles(world.folder,"Edit*.unity"));
            Assert.IsNotNull(StreamedWorld.OnlyWhole(world)); Assert.Throws<InvalidDataException>(()=>StreamedWorld.Edit(world,new[]{0})); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world));
            grid=StreamedWorld.Edit(world); joint=grid.GetComponentInChildren<FixedJoint>(); Assert.IsTrue(joint.connectedBody,"the link is still there");
            Object.DestroyImmediate(joint); EditorSceneManager.MarkSceneDirty(grid.gameObject.scene); StreamedWorld.Update(world);
            Assert.IsNull(StreamedWorld.OnlyWhole(world)); Assert.IsTrue(StreamedWorld.Edit(world,new[]{0}).tiles[0]);
        }

        [Test] public void FoldersAreSharedOutAndThingsStayWhole()
        {
            var grid=Whole(); var props=new GameObject("Props").transform; props.SetParent(grid.transform,false);
            var rocks=new GameObject("Rocks").transform; rocks.SetParent(props,false); rocks.localPosition=new Vector3(10,0,0); rocks.localScale=new Vector3(2,2,2); rocks.gameObject.layer=4;
            GameObject Cube(string name,Transform parent,float x,float z) { var cube=GameObject.CreatePrimitive(PrimitiveType.Cube); cube.name=name; cube.transform.SetParent(parent,true); cube.transform.position=grid.transform.position+new Vector3(x,100,z); return cube; }
            foreach(float x in new[]{100f,900}) foreach(float z in new[]{100f,900}) Cube($"rock {x} {z}",rocks,x,z);
            Cube("hidden",rocks,110,110).SetActive(false); GameObjectUtility.SetStaticEditorFlags(Cube("loose",grid.transform,900,100),StaticEditorFlags.BatchingStatic);
            // A prefab with its meshes below the root, half on each side of a border, and a cart of parts without one.
            var tower=new GameObject("tower"); foreach(float x in new[]{502f,522}) Cube("part",tower.transform,x,100); tower.AddComponent<LODGroup>(); tower.transform.SetParent(props,true);
            var cart=new GameObject("cart"); foreach(float x in new[]{502f,530}) Cube("wheel",cart.transform,x,900); cart.transform.SetParent(props,true);
            int at=(int)(grid.tiles[0].terrainData.size.x); Assert.AreEqual(512,at);

            var world=Split(grid);
            for(int i=0;i<4;i++)
            {
                float x=i%2==0?100:900, z=i/2==0?900:100;
                In(world,i,root=>
                {
                    var here=root.transform.Find("Props/Rocks"); Assert.AreEqual($"rock {x} {z}",here.Cast<Transform>().Single(t=>t.gameObject.name!="hidden").name); Assert.AreEqual(4,here.gameObject.layer); Assert.AreEqual(2,here.localScale.x);
                    var rock=here.Find($"rock {x} {z}"); Assert.AreEqual(world.transform.position+new Vector3(x,100,z),rock.position); Assert.AreEqual(1,rock.lossyScale.x,1e-4f); Assert.IsFalse(rock.gameObject.activeSelf); CollectionAssert.Contains(root.content,rock.gameObject);
                    if(i==2) { CollectionAssert.DoesNotContain(root.content,here.Find("hidden").gameObject,"what was switched off stays off"); }
                    if(i==3) { var loose=root.transform.Find("loose"); Assert.IsTrue(loose); Assert.AreEqual(0,(int)(GameObjectUtility.GetStaticEditorFlags(loose.gameObject)&StaticEditorFlags.BatchingStatic),"it moves with its tile"); }
                    return true;
                });
            }
            Assert.AreEqual(1,Enumerable.Range(0,4).Count(i=>In(world,i,r=>(bool)r.transform.Find("Props/tower"))),"one tower"); Assert.AreEqual(2,Enumerable.Range(0,4).Max(i=>In(world,i,r=>r.transform.Find("Props/tower")?r.transform.Find("Props/tower").childCount:0)));
            Assert.AreEqual(2,Enumerable.Range(0,4).Max(i=>In(world,i,r=>r.transform.Find("Props/cart")?r.transform.Find("Props/cart").childCount:0)),"the cart is not taken apart");

            grid=StreamedWorld.Edit(world); rocks=grid.transform.Find("Props/Rocks"); Assert.AreEqual(5,rocks.childCount); Assert.AreEqual(new Vector3(10,0,0),rocks.localPosition); Assert.IsFalse(rocks.Find("hidden").gameObject.activeSelf); Assert.IsTrue(rocks.Find("rock 100 100").gameObject.activeSelf);
            Assert.AreEqual(3,grid.transform.Find("Props").childCount); Assert.IsTrue(grid.transform.Find("loose")); StreamedWorld.Close(world);

            // A folder with nothing in the open tiles is still that folder afterwards.
            grid=StreamedWorld.Edit(world,new[]{0}); foreach(var rock in grid.transform.Find("Props/Rocks").Cast<Transform>().ToArray()) Object.DestroyImmediate(rock.gameObject); EditorSceneManager.MarkSceneDirty(grid.gameObject.scene);
            StreamedWorld.Update(world); grid=StreamedWorld.Edit(world); Assert.AreEqual(1,grid.transform.Cast<Transform>().Count(t=>t.name=="Props")); Assert.AreEqual(4,grid.transform.Find("Props/Rocks").childCount);
        }

        /// <summary>Heights along a side of the light mesh of a tile, in centimetres.</summary>
        static int[] Far(TerrainStreamer world,int tile,bool west)
        {
            using var all=MeshUtility.AcquireReadOnlyMeshData(world.tiles[tile].far.GetComponent<MeshFilter>().sharedMesh); using var points=new Unity.Collections.NativeArray<Vector3>(all[0].vertexCount,Unity.Collections.Allocator.Temp); all[0].GetVertices(points);
            int side=1; while(points[side].z==points[0].z) side++;
            return Enumerable.Range(0,side).Select(k=>Mathf.RoundToInt(points[k*side+(west?0:side-1)].y*100)).ToArray();
        }

        static void Sculpt(TerrainGrid grid) { var data=grid.tiles[0].terrainData; int n=data.heightmapResolution; var hill=data.GetHeights(n-9,0,9,n); for(int z=0;z<n;z++) for(int x=0;x<9;x++) hill[z,x]+=.02f*x/8; data.SetHeights(n-9,0,hill); EditorUtility.SetDirty(data); }
        static string Move(TerrainGrid grid) { var house=grid.transform.Find(City).GetChild(0); house.position+=new Vector3(20,0,0); house.name+=" moved"; EditorSceneManager.MarkSceneDirty(grid.gameObject.scene); return house.name; }
        static string[] All(TerrainStreamer world) => Enumerable.Range(0,4).SelectMany(i=>Houses(world,i)).OrderBy(n=>n).ToArray();
        static void Cancelled(string stage,float at,TestDelegate work) { ImportJob.Stop=(key,share)=>key==stage && share>=at; try { Assert.Throws<System.OperationCanceledException>(work); } finally { ImportJob.Stop=null; } }

        [TestCase("split",0f)] [TestCase("split",.4f)] [TestCase("split",.8f)] [TestCase("horizon",0f)] [TestCase("horizon",.5f)] public void ACancelledSplitPutsEverythingBack(string stage,float at)
        {
            var grid=Whole(); string[] folders=AssetDatabase.GetSubFolders("Assets"); int builds=EditorBuildSettings.scenes.Length;
            Cancelled(stage,at,()=>Streaming.Build(grid));
            Assert.AreEqual(1,SceneManager.sceneCount); Assert.IsEmpty(Object.FindObjectsByType<TerrainStreamer>(FindObjectsInactive.Include,FindObjectsSortMode.None)); CollectionAssert.AreEqual(folders,AssetDatabase.GetSubFolders("Assets")); Assert.AreEqual(builds,EditorBuildSettings.scenes.Length);
            grid=Object.FindObjectsByType<TerrainGrid>(FindObjectsSortMode.None).Single(); Assert.IsTrue(grid.tiles.All(t=>t && t.terrainData)); Assert.AreEqual(4,grid.transform.Find(City).childCount); Assert.AreSame(grid.transform.Find(City),grid.transform.Find(City).GetChild(0).parent);
            var world=Split(grid); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world)); Assert.AreEqual(4,All(world).Length);
        }

        [Test] public void ACancelledUpdateLosesNothing([Values("split","horizon")] string stage,[Values(0f,.35f)] float at,[Values(false,true)] bool some)
        {
            var world=Split(Whole()); var grid=StreamedWorld.Edit(world,some?new[]{0,1}:null); string name=Move(grid);
            Cancelled(stage,at,()=>StreamedWorld.Update(world));
            Assert.AreEqual(TilesAre.Older,StreamedWorld.State(world)); grid=StreamedWorld.Open(world); Assert.IsTrue(grid,"it is still open"); Assert.IsTrue(grid.transform.Find(City+"/"+name)); Assert.AreEqual(some?2:4,grid.tiles.Count(t=>t));
            Assert.IsTrue(world.tiles.All(t=>t.far && t.far.GetComponent<MeshFilter>().sharedMesh),"the light meshes stay until there are new ones");
            // Also after going away and coming back.
            StreamedWorld.Close(world); Assert.AreEqual(TilesAre.Older,StreamedWorld.State(world));
            StreamedWorld.Update(world); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world)); Assert.AreEqual(4,All(world).Length); CollectionAssert.Contains(All(world),name);
        }

        [TestCase(false)] [TestCase(true)] public void SculptingUpToAClosedTileLeavesNoCrackWithoutAnUpdate(bool elsewhere)
        {
            var world=Split(Whole()); Sculpt(StreamedWorld.Edit(world,new[]{0}));
            if(elsewhere) StreamedWorld.Edit(world,new[]{3}); StreamedWorld.Close(world);
            Assert.AreEqual(TilesAre.Older,StreamedWorld.State(world)); CollectionAssert.IsSupersetOf(StreamedWorld.Behind(world),new[]{0,1});
            void Whole_() { var east=In(world,1,r=>Edge(r.terrain.terrainData,true)); var west=In(world,0,r=>Edge(r.terrain.terrainData,false)); for(int k=0;k<east.Length;k++) Assert.AreEqual(west[k],east[k],1e-4f,"a crack at "+k); }
            Whole_(); StreamedWorld.Update(world); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world)); Whole_(); CollectionAssert.AreEqual(Far(world,0,false),Far(world,1,true));
        }

        [Test] public void WhatWasBroughtInIsNeverInNeitherScene()
        {
            var world=Split(Whole()); var main=world.gameObject.scene; var grid=StreamedWorld.Edit(world,new[]{2});
            var tent=GameObject.CreatePrimitive(PrimitiveType.Cube); tent.name="tent"; tent.transform.position=grid.transform.position+new Vector3(100,100,100); SceneManager.MoveGameObjectToScene(tent,main); EditorSceneManager.SaveScene(main);
            WorldOutside.Bring(grid,new[]{tent}); var at=tent.transform.position; Scene[] asked=null;
            // Stay, then away without saving: it is back where it was.
            StreamedWorld.Ask=scenes=> { asked=scenes; return false; }; Assert.IsFalse(StreamedWorld.Close(world)); CollectionAssert.AreEquivalent(new[]{grid.gameObject.scene,main},asked); Assert.AreSame(grid.transform,tent.transform.parent);
            StreamedWorld.Ask=_=>true; Assert.IsTrue(StreamedWorld.Close(world)); Assert.IsTrue(tent); Assert.AreEqual(main,tent.scene); Assert.IsNull(tent.transform.parent); Assert.AreEqual(at,tent.transform.position); Assert.IsTrue(main.isDirty);
            // Saved, it is in the world and only there, and a later change that is not saved does not bring it back.
            StreamedWorld.Ask=ask; grid=StreamedWorld.Edit(world,new[]{2}); WorldOutside.Bring(grid,new[]{tent}); Assert.IsTrue(StreamedWorld.Close(world)); Assert.IsFalse(main.isDirty); Assert.IsFalse(main.GetRootGameObjects().Any(o=>o.name=="tent"));
            grid=StreamedWorld.Edit(world,new[]{2}); Assert.IsTrue(grid.transform.Find("tent")); Move(grid); StreamedWorld.Ask=_=>true; StreamedWorld.Close(world); Assert.IsFalse(main.GetRootGameObjects().Any(o=>o.name=="tent"));
            StreamedWorld.Update(world); Assert.IsTrue(In(world,2,r=>(bool)r.transform.Find("tent")));
        }

        [TestCase(false)] [TestCase(true)] public void ALostWorldFileIsMadeAgainWhileSomeTilesAreOpen(bool open)
        {
            var grid=Whole(); var camp=new GameObject("Camp"); camp.transform.SetParent(grid.transform,false); foreach(float x in new[]{100f,900}) { var tent=GameObject.CreatePrimitive(PrimitiveType.Cube); tent.transform.SetParent(camp.transform); tent.transform.position=grid.transform.position+new Vector3(x,100,100); }
            var world=Split(grid); grid=StreamedWorld.Edit(world,new[]{0}); string name=Move(grid); var ground=StreamedWorld.FileOf(world.folder).ground.ToArray();
            if(open) EditorSceneManager.SaveScene(grid.gameObject.scene); else StreamedWorld.Close(world);
            AssetDatabase.DeleteAsset(world.folder+"/World.asset"); Assert.AreEqual(TilesAre.Unknown,StreamedWorld.State(world));
            StreamedWorld.Update(world); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world)); Assert.AreEqual(4,All(world).Length); CollectionAssert.Contains(All(world),name); CollectionAssert.AreEqual(ground,StreamedWorld.FileOf(world.folder).ground);
            grid=StreamedWorld.Edit(world); Assert.IsTrue(grid.tiles.All(t=>t)); Assert.AreEqual(2,grid.transform.Find("Camp").childCount); Assert.AreEqual(1,grid.transform.Cast<Transform>().Count(t=>t.name=="Camp"));
        }

        [Test] public void SceneryOutsideIsFoundAndBroughtIn()
        {
            var grid=Whole(); GameObject Cube(string name,float x) { var cube=GameObject.CreatePrimitive(PrimitiveType.Cube); cube.name=name; cube.transform.position=grid.transform.position+new Vector3(x,100,100); return cube; }
            var statue=Cube("statue",900); Cube("far away",5000); Cube("player",100).AddComponent<Rigidbody>(); new GameObject("camera",typeof(Camera)).transform.position=grid.transform.position+new Vector3(100,100,100);
            var fence=new GameObject("fence",typeof(LODGroup)); foreach(float x in new[]{10f,900}) Cube("post",x).transform.SetParent(fence.transform,true); fence.transform.SetParent(grid.transform,true);
            CollectionAssert.AreEqual(new[]{statue},WorldOutside.Of(grid)); Assert.AreEqual("fence",WorldOutside.Large(grid).Single().item.name);
            var at=statue.transform.position; WorldOutside.Bring(grid,WorldOutside.Of(grid)); Assert.AreEqual(at,statue.transform.position); Assert.AreSame(grid.transform,statue.transform.parent); Assert.IsEmpty(WorldOutside.Of(grid));

            var world=Split(grid); Assert.IsTrue(In(world,3,r=>(bool)r.transform.Find("statue"))); Assert.IsTrue(GameObject.Find("player"),"what moves stays in the main scene");
            // While the world is open, new objects land in the main scene.
            grid=StreamedWorld.Edit(world,new[]{2}); var tent=Cube("tent",100); SceneManager.MoveGameObjectToScene(tent,world.gameObject.scene); Cube("closed",900); CollectionAssert.AreEqual(new[]{tent},WorldOutside.Of(grid),"not over a closed tile");
            WorldOutside.Bring(grid,new[]{tent}); StreamedWorld.Update(world); Assert.IsTrue(In(world,2,r=>(bool)r.transform.Find("tent")));
        }
    }
}
