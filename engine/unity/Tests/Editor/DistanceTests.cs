using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using NUnit.Framework;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using YmirLand.Editor;

namespace YmirLand.Tests
{
    /// <summary>Groups of things that are shown up to a distance of their own.</summary>
    public class DistanceTests
    {
        [Test] public void EveryFolderIsAGroupAndKeepsItsDistance()
        {
            using var small=new SmallWorld("groups"); SmallWorld.Save(); var result=new WorldImport.Result();
            WorldImport.Run(new WorldImport.Options{from=WorldImport.Look(small.terrain),roads=RoadChoice.Simple,buildings=BuildingChoice.Simple,trees=small.Tree},result); var grid=result.grid;
            var rocks=new GameObject("Rocks").transform; var props=new GameObject("Props").transform; props.SetParent(grid.transform,false); rocks.SetParent(props,false);
            foreach(float x in new[]{100f,400,900}) { var rock=GameObject.CreatePrimitive(PrimitiveType.Cube); rock.transform.SetParent(rocks,true); rock.transform.position=grid.transform.position+new Vector3(x,100,100); }
            var world=Streaming.Build(grid); EditorSceneManager.SaveScene(SceneManager.GetActiveScene());
            CollectionAssert.IsSubsetOf(new[]{"YmirLand City","YmirLand Roads","YmirLand Vegetation","Props/Rocks"},world.groups.Select(g=>g.name).ToArray()); Assert.IsTrue(world.groups.All(g=>g.distance==0),"as before until someone asks for less");
            world.SetDistance("Props",200); world.SetDistance("YmirLand City",700);
            Assert.AreEqual(200,world.DistanceOf("Props/Rocks"),"from the folder it is in"); Assert.AreEqual(float.PositiveInfinity,world.DistanceOf("YmirLand Roads")); world.SetDistance("Props/Rocks",90000); Assert.AreEqual(world.loadDistance,world.DistanceOf("Props/Rocks"),"never farther than tiles");
            foreach(var tile in world.tiles)
            {
                var scene=EditorSceneManager.OpenScene(tile.scene,OpenSceneMode.Additive); var root=scene.GetRootGameObjects().Single().GetComponent<StreamedTile>();
                CollectionAssert.AreEquivalent(root.content,root.groups.SelectMany(g=>g.cells).SelectMany(c=>c.items).ToArray(),"each thing is in one cell");
                foreach(var cell in root.groups.Where(g=>g.name=="YmirLand City").SelectMany(g=>g.cells)) Assert.That(cell.area.width,Is.InRange(5,40)); EditorSceneManager.CloseScene(scene,true);
            }
            StreamedWorld.Edit(world,new[]{0}); StreamedWorld.Update(world); Assert.AreEqual(700,world.DistanceOf("YmirLand City")); CollectionAssert.Contains(world.groups.Select(g=>g.name).ToArray(),"YmirLand Vegetation");
            StreamedWorld.Edit(world); StreamedWorld.Update(world); Assert.AreEqual(700,world.DistanceOf("YmirLand City"));
        }

        [Test] public void ThingsComeAndGoByTheirOwnDistance()
        {
            const BindingFlags inside=BindingFlags.NonPublic|BindingFlags.Instance; var world=new GameObject("world").AddComponent<TerrainStreamer>(); var tile=new GameObject("tile").AddComponent<StreamedTile>(); tile.transform.position=new Vector3(1000,0,0);
            try
            {
                StreamedTile.Cell At(string name,float x) { var item=new GameObject(name); item.transform.SetParent(tile.transform,false); item.transform.localPosition=new Vector3(x,0,0); item.SetActive(false); return new StreamedTile.Cell{area=new Rect(x-5,-5,10,10),items=new[]{item}}; }
                tile.groups=new[]{new StreamedTile.Group{name="Trees",cells=new[]{At("near",0),At("far",400)}},new StreamedTile.Group{name="Houses",cells=new[]{At("house",400)}}};
                world.SetDistance("Trees",200);
                T Field<T>(string name) => (T)typeof(TerrainStreamer).GetField(name,inside).GetValue(world); void Call(string name,params object[] with) => typeof(TerrainStreamer).GetMethod(name,inside).Invoke(world,with);
                typeof(TerrainStreamer).GetField("roots",inside).SetValue(world,new[]{tile}); typeof(TerrainStreamer).GetField("shown",inside).SetValue(world,new[]{new[]{new bool[2],new bool[1]}}); world.budget=1000;
                string On(float x) { var points=Field<List<Vector3>>("points"); points.Clear(); points.Add(new Vector3(x,0,0)); Call("Reveal",0); Call("Show"); return string.Join(" ",tile.GetComponentsInChildren<Transform>().Skip(1).Select(t=>t.name)); }
                Assert.AreEqual("near house",On(1000)); Assert.AreEqual("near house",On(790),"it stays a little longer"); Assert.AreEqual("house",On(700)); Assert.AreEqual("house",On(790),"and comes back at the distance"); Assert.AreEqual("near house",On(800));
                Assert.AreEqual("far house",On(1390)); world.SetDistance("Trees",0); Assert.AreEqual("near far house",On(1390),"without a distance everything is shown");
            }
            finally { Object.DestroyImmediate(world.gameObject); Object.DestroyImmediate(tile.gameObject); }
        }
    }
}
