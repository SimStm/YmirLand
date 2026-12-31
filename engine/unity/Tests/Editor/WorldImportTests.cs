using System.IO;
using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;
using YmirLand.Editor;

namespace YmirLand.Tests
{
    /// <summary>A whole world from one window: terrain, roads, buildings, trees and tiles.</summary>
    public class WorldImportTests
    {
        SmallWorld world; TerrainBuilderWindow window;

        [SetUp] public void Make() { world=new SmallWorld(); }
        [TearDown] public void Clean() { if(window) Object.DestroyImmediate(window); world.Dispose(); }

        WorldImport.Options All(RoadChoice roads,bool split=false) => new WorldImport.Options{from=WorldImport.Look(world.terrain),roads=roads,buildings=BuildingChoice.Simple,trees=world.Tree,split=split};

        [Test] public void AnExportSaysWhatIsInIt()
        {
            var found=WorldImport.Look(world.terrain);
            Assert.AreEqual(2,found.columns); Assert.AreEqual(1024,found.Side); Assert.AreEqual(32,found.roads); Assert.AreEqual(4,found.buildings); Assert.AreEqual(2,found.trees);
            Assert.IsTrue(found.surfaceRoads); Assert.Greater(found.roadLength,3000);
            Assert.AreEqual(CityImporter.StreetLook.Japan,CityImporter.LookOf(found.latitude,found.longitude));
        }

        [Test] public void ACityOfAnotherAreaIsNotTaken()
        {
            string city=world.folder+"/city.json"; File.WriteAllText(city,File.ReadAllText(city).Replace("\"frame_id\":\"small\"","\"frame_id\":\"other\""));
            Assert.AreEqual("",WorldImport.Look(world.terrain).city);
            Assert.Throws<InvalidDataException>(()=>WorldImport.Look(world.terrain,city));
        }

        [Test] public void EverythingComesInOrderAndOnlyOnce()
        {
            var result=new WorldImport.Result(); var o=All(RoadChoice.Simple); o.trees=null;
            WorldImport.Run(o,result);
            CollectionAssert.AreEqual(new[]{"terrain","roads","buildings"},result.made);
            var grid=result.grid; Assert.IsTrue(grid.roadsLevelled); Assert.IsFalse(grid.roadNetwork);
            Assert.AreEqual(4,grid.transform.Find("YmirLand City").childCount);
            // Again with trees: only they are missing.
            result=new WorldImport.Result(); o=All(RoadChoice.Simple);
            WorldImport.Run(o,result,grid);
            CollectionAssert.AreEqual(new[]{"trees"},result.made); Assert.AreSame(grid,result.grid);
            Assert.AreEqual(2,grid.transform.Find("YmirLand Vegetation").childCount);
            Assert.IsEmpty(WorldImport.Stages(o,grid));
        }

        [Test] public void NoRoadsMeansNoRoads()
        {
            var result=new WorldImport.Result(); WorldImport.Run(All(RoadChoice.None),result);
            CollectionAssert.AreEqual(new[]{"terrain","buildings","trees"},result.made); Assert.IsFalse(WorldImport.HasRoads(result.grid));
        }

        [TestCase(RoadChoice.Simple)] [TestCase(RoadChoice.ArcadeRoadBuilder)] public void TheWorldIsSplitAtTheEnd(RoadChoice roads)
        {
            if(roads==RoadChoice.ArcadeRoadBuilder && !CityImporter.ArcadeSplits) Assert.Ignore("Arcade Road Builder is not in this project.");
            CityImporter.ArcadeRoads=roads!=RoadChoice.ArcadeRoadBuilder;   // the choice wins over the menu, and leaves it as it was
            SmallWorld.Save();
            var result=new WorldImport.Result(); WorldImport.Run(All(roads,true),result);
            Assert.AreEqual("terrain,roads,buildings,trees,tiles",string.Join(",",result.made)); Assert.IsTrue(result.world); Assert.IsFalse(result.grid);
            Assert.AreEqual(roads!=RoadChoice.ArcadeRoadBuilder,CityImporter.ArcadeRoads);
            foreach(var tile in result.world.tiles)
            {
                var scene=EditorSceneManager.OpenScene(tile.scene,OpenSceneMode.Additive); var root=scene.GetRootGameObjects().Single();
                Assert.AreEqual(1,root.transform.Find("YmirLand City").childCount,tile.scene);
                Assert.IsTrue(root.transform.Find(roads==RoadChoice.Simple?"YmirLand Roads":"Arcade Roads"),tile.scene);
                EditorSceneManager.CloseScene(scene,true);
            }
        }

        [Test] public void ASceneWithoutAFileIsToldBeforeAnythingIsImported()
        {
            var result=new WorldImport.Result();
            Assert.Throws<InvalidDataException>(()=>WorldImport.Run(All(RoadChoice.Simple,true),result));
            Assert.IsEmpty(result.made); Assert.IsFalse(result.grid); Assert.IsFalse(Object.FindFirstObjectByType<TerrainGrid>());
        }

        [Test] public void TheWindowShowsTheChoicesOfTheMenu()
        {
            window=ScriptableObject.CreateInstance<TerrainBuilderWindow>(); window.OpenCards("Import"); window.Export(world.terrain);
            window.Want(RoadChoice.Simple,BuildingChoice.Modular,true);
            var root=window.rootVisualElement;
            Assert.AreEqual(CityImporter.ArcadeRoadsInstalled,root.Q<Button>("Roads Arcade Road Builder").enabledSelf,"dimmed without the asset");
            if(!CityImporter.ArcadeRoadsInstalled) Assert.IsTrue(root.Query<Label>().ToList().Any(l=>l.text.Contains("it is not in this project")),"and it says why");
            Assert.IsTrue(root.Q<Button>("import world").enabledSelf);
            bool roofs=CityImporter.PitchedRoofs; var colliders=CityImporter.Colliders;
            try
            {
                CityImporter.PitchedRoofs=true; CityImporter.Colliders=BuildingColliders.Everywhere; window.OpenCards("Import"); root=window.rootVisualElement;
                Assert.IsTrue(root.Query<Toggle>().ToList().Single(t=>t.label=="Pitched Roofs").value);
                Assert.AreEqual(BuildingColliders.Everywhere,root.Query<EnumField>().ToList().Single(t=>t.label=="Colliders").value);
                var wanted=window.Wanted; Assert.AreEqual(RoadChoice.Simple,wanted.roads); Assert.AreEqual(BuildingChoice.Modular,wanted.buildings); Assert.IsTrue(wanted.split);
            }
            finally { CityImporter.PitchedRoofs=roofs; CityImporter.Colliders=colliders; }
        }
    }
}
