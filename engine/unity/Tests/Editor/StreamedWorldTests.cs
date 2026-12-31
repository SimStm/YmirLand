using System.IO;
using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;
using YmirLand.Editor;

namespace YmirLand.Tests
{
    /// <summary>To and fro between the tiles of a world and the world to edit.</summary>
    public class StreamedWorldTests
    {
        SmallWorld small; TerrainBuilderWindow window;

        [SetUp] public void Make() { small=new SmallWorld(); }
        [TearDown] public void Clean() { if(window) Object.DestroyImmediate(window); small.Dispose(); }

        TerrainStreamer Split(RoadChoice roads=RoadChoice.Simple)
        {
            if(roads==RoadChoice.ArcadeRoadBuilder && !CityImporter.ArcadeSplits) Assert.Ignore("Arcade Road Builder is not in this project.");
            SmallWorld.Save(); var result=new WorldImport.Result();
            WorldImport.Run(new WorldImport.Options{from=WorldImport.Look(small.terrain),roads=roads,buildings=BuildingChoice.Simple,split=true},result);
            EditorSceneManager.SaveScene(SceneManager.GetActiveScene());
            return result.world;
        }

        static string[] Houses(TerrainStreamer world,int tile)
        {
            var scene=EditorSceneManager.OpenScene(world.tiles[tile].scene,OpenSceneMode.Additive);
            try { var city=scene.GetRootGameObjects().Single().transform.Find("YmirLand City"); return city?city.Cast<Transform>().Select(t=>t.name).ToArray():new string[0]; }
            finally { EditorSceneManager.CloseScene(scene,true); }
        }

        [TestCase(RoadChoice.Simple)] [TestCase(RoadChoice.ArcadeRoadBuilder)] public void ToAndFro(RoadChoice roads)
        {
            var world=Split(roads);
            Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world)); Assert.IsNull(StreamedWorld.Open(world)); Assert.IsTrue(StreamedWorld.CanEdit(world));

            var grid=StreamedWorld.Edit(world);
            Assert.AreSame(world,StreamedWorld.Of(grid)); Assert.IsTrue(StreamedWorld.IsPart(grid)); Assert.AreSame(grid,StreamedWorld.Edit(world),"it opens once");
            Assert.IsTrue(SceneVisibilityManager.instance.IsHidden(world.tiles[0].far.gameObject),"the light meshes do not cover the ground");
            Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world),"looking changes nothing");

            // A house moves from the north west to the south east. Away and back without updating: the tiles are behind.
            var house=grid.transform.Find("YmirLand City").GetChild(0); string name=house.name; house.position+=new Vector3(500,0,-500); EditorSceneManager.MarkSceneDirty(grid.gameObject.scene);
            Assert.IsTrue(StreamedWorld.Unsaved(world)); Assert.AreEqual(TilesAre.Older,StreamedWorld.State(world));
            Assert.IsTrue(StreamedWorld.Close(world)); Assert.AreEqual(1,SceneManager.sceneCount); Assert.IsFalse(SceneVisibilityManager.instance.IsHidden(world.tiles[0].far.gameObject));
            Assert.IsFalse(StreamedWorld.Unsaved(world)); Assert.AreEqual(TilesAre.Older,StreamedWorld.State(world));
            CollectionAssert.Contains(Houses(world,0),name);

            // Update works with the world closed, and leaves it closed.
            Assert.AreSame(world,StreamedWorld.Update(world));
            Assert.AreEqual(1,SceneManager.sceneCount); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world));
            CollectionAssert.DoesNotContain(Houses(world,0),name); CollectionAssert.Contains(Houses(world,3),name);
        }

        [Test] public void NewGroundMakesTheTilesOlder()
        {
            var world=Split(); var grid=StreamedWorld.Edit(world);
            GridHeights.Move(grid,new[]{0},5,0);
            Assert.AreEqual(TilesAre.Older,StreamedWorld.State(world)); StreamedWorld.Close(world); Assert.AreEqual(TilesAre.Older,StreamedWorld.State(world));
            StreamedWorld.Update(world); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world));
        }

        [Test] public void AWorldOfAnOlderVersionSaysThatItDoesNotKnow()
        {
            var world=Split(); AssetDatabase.DeleteAsset(world.folder+"/World.asset");
            Assert.AreEqual(TilesAre.Unknown,StreamedWorld.State(world));
            StreamedWorld.Update(world); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world));
        }

        [Test] public void TheWindowKeepsTheWorldInSight()
        {
            SmallWorld.Save(); window=ScriptableObject.CreateInstance<TerrainBuilderWindow>(); window.OpenCards("World","Import"); window.Export(small.terrain); window.Want(RoadChoice.None,BuildingChoice.Simple,true);
            var result=new WorldImport.Result(); WorldImport.Run(window.Wanted,result); window.Use(result.world);
            var root=window.rootVisualElement;
            string Said() => root.Q<Label>("world state").text; Button Named(string text) => root.Query<Button>().ToList().SingleOrDefault(b=>b.text==text);
            StringAssert.Contains("Split into 4 tiles",Said()); Assert.IsTrue(Named("Edit Whole World").enabledSelf); Assert.IsNull(Named("Import World")); Assert.IsNotNull(root.Q("tile3"),"the map is there without the terrain");

            window.Use(StreamedWorld.Edit(result.world));
            StringAssert.Contains("Open for editing",Said()); Assert.IsFalse(Named("Edit Whole World").enabledSelf); Assert.IsTrue(Named("Update Tiles").enabledSelf); Assert.IsNotNull(Named("Import What Is Missing"),"more can be imported");
            Assert.IsNull(Named("Split World into Tiles")); Assert.IsFalse(window.Wanted.split);

            StreamedWorld.Update(result.world); window.OpenCards("World");
            StringAssert.Contains("Split into 4 tiles",Said());
        }

        [Test] public void AWindowWithNothingChosenTakesTheOnlyWorld()
        {
            Split(); window=ScriptableObject.CreateInstance<TerrainBuilderWindow>(); window.OpenCards("World");
            Assert.IsNotNull(window.rootVisualElement.Q<Label>("world state"));
        }
    }
}
