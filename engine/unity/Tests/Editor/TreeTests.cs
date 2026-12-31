using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using UnityEngine.UIElements;
using YmirLand.Editor;

namespace YmirLand.Tests
{
    public sealed class TreeTests
    {
        SmallWorld world; TerrainBuilderWindow window; readonly List<string> made=new List<string>();

        [SetUp] public void Make() { world=new SmallWorld(); }
        [TearDown] public void Clean() { if(window) Object.DestroyImmediate(window); foreach(string path in made) AssetDatabase.DeleteAsset(path); made.Clear(); world.Dispose(); }

        GameObject Tree(string name)
        {
            string path=$"Assets/YmirLand {name}.prefab"; made.Add(path);
            var cube=GameObject.CreatePrimitive(PrimitiveType.Cube);
            try { return PrefabUtility.SaveAsPrefabAsset(cube,path); } finally { Object.DestroyImmediate(cube); }
        }

        static TreeModel Model(GameObject prefab,TreeKind kind,float share=1) => new TreeModel{prefab=prefab,kind=kind,share=share};
        static int Count(CityImporter.TreePalette p,string leaf,GameObject of) => Enumerable.Range(0,4000).Count(i=>p.Pick(leaf,"forest:"+i%80+":"+i/80)==of);

        [Test] public void ATypeTakesAsManyModelsAsThereAre()
        {
            var oaks=Enumerable.Range(0,6).Select(i=>Tree("oak "+i)).ToArray(); var pine=Tree("pine"); var any=Tree("any");
            var p=new CityImporter.TreePalette{models=oaks.Select(o=>Model(o,TreeKind.Broadleaved)).Append(Model(pine,TreeKind.Needleleaved)).Append(Model(any,TreeKind.Any)).ToList()};
            foreach(var oak in oaks) Assert.AreEqual(4000/6,Count(p,"broadleaved",oak),90,oak.name);
            Assert.AreEqual(4000,Count(p,"needleleaved",pine)); Assert.AreEqual(4000,Count(p,"palm",any)); Assert.AreEqual(4000,Count(p,"unknown",any));
            Assert.AreSame(p.Pick("broadleaved","node/7"),p.Pick("broadleaved","node/7"));
        }

        [Test] public void HowOftenDecidesBetweenModelsOfOneType()
        {
            var a=Tree("a"); var b=Tree("b"); var never=Tree("never");
            var p=new CityImporter.TreePalette{models={Model(a,TreeKind.Palm,.75f),Model(b,TreeKind.Palm,.25f),Model(never,TreeKind.Palm,0),Model(null,TreeKind.Palm)}};
            Assert.AreEqual(3000,Count(p,"palm",a),120); Assert.AreEqual(1000,Count(p,"palm",b),120); Assert.AreEqual(0,Count(p,"palm",never));
            Assert.IsTrue(p.Has(TreeKind.Palm)); Assert.IsFalse(p.Has(TreeKind.Broadleaved)); Assert.IsNull(p.Pick("broadleaved","x"));
            Assert.IsFalse(new CityImporter.TreePalette{models={Model(null,TreeKind.Any)}}.Any);
        }

        [Test] public void TheMapPlantsEachTreeWithAModelOfItsType()
        {
            var oak=Tree("oak"); var other=Tree("other"); var found=WorldImport.Look(world.terrain);
            CollectionAssert.AreEqual(new[]{1,1,0,0},found.leaves);
            var result=new WorldImport.Result();
            WorldImport.Run(new WorldImport.Options{from=found,roads=RoadChoice.None,buildings=BuildingChoice.None,trees=new CityImporter.TreePalette{models={Model(oak,TreeKind.Broadleaved),Model(other,TreeKind.Any)}}},result);
            var planted=result.grid.transform.Find("YmirLand Vegetation").Cast<Transform>().Select(t=>PrefabUtility.GetCorrespondingObjectFromSource(t.gameObject)).ToArray();
            CollectionAssert.AreEqual(new[]{oak,other},planted);
        }

        [Test] public void TheWindowTakesPrefabsAndReadsTheTypeFromTheName()
        {
            var pine=Tree("ScotsPine_02"); var palm=Tree("coconut palm"); var odd=Tree("Spineless");
            window=TerrainBuilderWindow.Open(); window.Export(world.terrain); window.OpenCards("Import");
            Assert.IsFalse(window.Wanted.trees.Any);
            var list=window.rootVisualElement.Q<TreeList>(); list.Bring(pine,palm,odd,pine);
            var models=window.Wanted.trees.models;
            CollectionAssert.AreEqual(new[]{pine,palm,odd},models.Select(m=>m.prefab)); CollectionAssert.AreEqual(new[]{TreeKind.Needleleaved,TreeKind.Palm,TreeKind.Any},models.Select(m=>m.kind));
            Assert.AreEqual(3,window.rootVisualElement.Q<TreeList>().Query<EnumField>().ToList().Count);
        }

        [Test] public void ThePictureOfThePaintedGroundKnowsItsPlaceInTheFile()
        {
            var result=new WorldImport.Result();
            WorldImport.Run(new WorldImport.Options{from=WorldImport.Look(world.terrain),roads=RoadChoice.None,buildings=BuildingChoice.None},result);
            var grid=result.grid; GroundPainter.Paint(grid,GroundSet.Of(grid),null);
            string file=System.IO.File.ReadAllText(AssetDatabase.GetAssetPath(grid.tiles[0].materialTemplate));
            StringAssert.IsMatch(@"_PictureArea: \{r: \S+, g: \S+, b: 0\.00097",file);
        }
    }
}
