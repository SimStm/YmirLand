using System.Collections.Generic;
using System.Globalization;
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
    /// <summary>Roads of Arcade Road Builder in the tiles of a streamed terrain. Ignored in a project without that asset.</summary>
    public class ArcadeStreamingTests
    {
        const int Side=1024, N=129; const string Main="Assets/YmirLand arcade test.unity", Types="Assets/Road Types";
        string folder, made, output, parts; TerrainGrid grid; bool arcade, types; EditorBuildSettingsScene[] scenes; string[] before;

        static string[] Folders() => AssetDatabase.IsValidFolder(Places.Output)?AssetDatabase.GetSubFolders(Places.Output):new string[0];

        [SetUp] public void Make()
        {
            if(!CityImporter.ArcadeSplits) Assert.Ignore("Arcade Road Builder is not in this project.");
            before=Folders(); scenes=EditorBuildSettings.scenes; types=AssetDatabase.IsValidFolder(Types); made=parts=null;
            arcade=CityImporter.ArcadeRoads; CityImporter.ArcadeRoads=true;
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            folder=Path.GetFullPath("Temp/arcade streaming"); Directory.CreateDirectory(folder+"/tiles");
            // Steep enough for walls, with ground of its own behind them.
            var land=new byte[2,2][]; for(int r=0;r<2;r++) for(int c=0;c<2;c++) { var h=land[c,r]=new byte[N*N*2]; for(int z=0;z<N;z++) for(int x=0;x<N;x++) { int v=(int)((.5f+.08f*Mathf.Sin((c*(N-1)+x)*.16f)*Mathf.Sin((r*(N-1)+z)*.16f))*65535), i=(z*N+x)*2; h[i]=(byte)v; h[i+1]=(byte)(v>>8); } }
            var picture=new Texture2D(32,32,TextureFormat.RGB24,false); var png=picture.EncodeToPNG(); Object.DestroyImmediate(picture);
            for(int r=0;r<2;r++) for(int c=0;c<2;c++) { File.WriteAllBytes($"{folder}/tiles/{c}_{r}.r16",land[c,r]); File.WriteAllBytes($"{folder}/tiles/{c}_{r}.png",png); }
            File.WriteAllText(folder+"/terrain.json",$"{{\"version\":1,\"columns\":2,\"rows\":2,\"resolution\":{N},\"colorResolution\":32,\"tileSize\":{Side/2},\"originX\":0,\"originZ\":0,\"baseY\":0,\"height\":200,\"rowOrder\":\"north-to-south\",\"encoding\":\"uint16-le\",\"frameId\":\"arcade\"}}");
            var roads=new List<string>();
            foreach(int at in new[]{150,400,650,900}) for(int k=0;k<4;k++)
            {
                int a=k==0?30:k*250-100, b=k==3?1000:k*250+150;
                foreach(string line in new[]{$"{a},0,{at},{b},0,{at}",$"{at},0,{a},{at},0,{b}"}) roads.Add($"{{\"id\":\"{roads.Count}\",\"class\":\"residential\",\"surface\":\"asphalt\",\"width\":6,\"xyz\":[{line}]}}");
            }
            File.WriteAllText(folder+"/city.json",$"{{\"format\":\"ymirland.city\",\"version\":1,\"frame\":{{\"frame_id\":\"arcade\",\"origin\":\"northwest\",\"units\":\"m\",\"width_m\":{Side},\"depth_m\":{Side}}},\"buildings\":[],\"roads\":[{string.Join(",",roads)}]}}");
            grid=TerrainImporter.Import(folder+"/terrain.json"); output=Path.GetDirectoryName(AssetDatabase.GetAssetPath(grid.tiles[0].terrainData)).Replace('\\','/');
            CityImporter.Import(folder+"/city.json",grid,true);
            EditorSceneManager.SaveScene(SceneManager.GetActiveScene(),Main);
        }

        [TearDown] public void Clean()
        {
            if(folder==null) return;
            CityImporter.ArcadeRoads=arcade; EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            if(made!=null) AssetDatabase.DeleteAsset(made);
            if(output!=null) AssetDatabase.DeleteAsset(output);
            if(parts!=null) AssetDatabase.DeleteAsset(parts);
            foreach(var f in Folders()) if(!before.Contains(f)) AssetDatabase.DeleteAsset(f);
            AssetDatabase.DeleteAsset(Main); if(!types) AssetDatabase.DeleteAsset(Types);
            EditorBuildSettings.scenes=scenes; Directory.Delete(folder,true); folder=null;
        }

        static void Cancelled(string stage,TestDelegate work) { ImportJob.Stop=(key,share)=>key==stage && share>.3; try { Assert.Throws<System.OperationCanceledException>(work); } finally { ImportJob.Stop=null; } }

        /// <summary>Places on roads that are away from intersections.</summary>
        static IEnumerable<Vector3> Places_()
        {
            foreach(int at in new[]{150,400,650,900}) foreach(int along in new[]{90,275,525,775,950}) { yield return new Vector3(along,190,Side-at); yield return new Vector3(at,190,Side-along); }
        }

        static float Height(Vector3 from) => Physics.Raycast(from,Vector3.down,out var hit,190) && hit.collider is MeshCollider ? hit.point.y : -1;

        [Test] public void EveryTileBringsItsRoads()
        {
            Assert.IsTrue(grid.roadNetwork); Physics.SyncTransforms();
            var corner=grid.transform.position; var heights=Places_().Select(p=>Height(p+corner)).ToArray();
            Assert.IsTrue(heights.All(h=>h>0),"the network is solid to begin with");

            var world=Streaming.Build(grid); made=world.folder;
            Assert.AreEqual(1,SceneManager.sceneCount); Assert.AreEqual(4,world.tiles.Length);
            Look(world,heights);

            // Again, from the scene with the whole grid.
            var source=StreamedWorld.Edit(world).gameObject.scene;
            grid=source.GetRootGameObjects().Select(g=>g.GetComponent<TerrainGrid>()).First(g=>g);
            Assert.IsTrue(grid.roadNetwork,"the roads can still be edited there"); Assert.IsTrue(CityImporter.ArcadeShapes(grid));
            int files=Directory.GetFiles(made,"Arcade_*.asset").Length;
            // Stopped once the roads of before are gone: the tiles are older, the network is still there, and the next time finishes it.
            Cancelled("split",()=>Streaming.Build(grid)); Assert.AreEqual(TilesAre.Older,StreamedWorld.State(world)); grid=StreamedWorld.Open(world); Assert.IsTrue(grid.roadNetwork);
            world=Streaming.Build(grid);
            Assert.AreEqual(files,Directory.GetFiles(made,"Arcade_*.asset").Length,"nothing is left of the first split");
            Look(world,heights);
        }

        [Test] public void AMapInPartsBringsItsRoadsToo()
        {
            // The same roads again, in parts of 12, on a terrain of their own.
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); AssetDatabase.DeleteAsset(output);
            grid=TerrainImporter.Import(folder+"/terrain.json"); output=Path.GetDirectoryName(AssetDatabase.GetAssetPath(grid.tiles[0].terrainData)).Replace('\\','/');
            EditorSceneManager.SaveScene(SceneManager.GetActiveScene(),Main); AssetDatabase.SaveAssets();
            var type=System.Type.GetType("ArcadeRoadBuilder.Editor.ARBPartImport, ArcadeRoadBuilder.Editor"); var choices=System.Activator.CreateInstance(System.Type.GetType("ArcadeRoadBuilder.Editor.ARBImportSettings, ArcadeRoadBuilder.Editor"));
            var import=type.GetMethod("Begin").Invoke(null,new[]{File.ReadAllText(folder+"/city.json"),"arcade",choices,12}); parts=(string)type.GetProperty("Folder").GetValue(import);
            type.GetMethod("Continue").Invoke(import,new object[]{null});
            grid=Object.FindFirstObjectByType<TerrainGrid>(); Assert.IsFalse(grid.roadNetwork); Assert.IsTrue(CityImporter.ArcadeShapes(grid));
            var world=Streaming.Build(grid); made=world.folder; Assert.AreEqual(1,SceneManager.sceneCount);
            Look(world,null);
            var source=StreamedWorld.Edit(world).gameObject.scene;
            grid=source.GetRootGameObjects().Select(g=>g.GetComponent<TerrainGrid>()).First(g=>g); Assert.IsTrue(CityImporter.ArcadeShapes(grid),"the parts still shape the terrain");
            world=Streaming.Build(grid); Look(world,null); EditorSceneManager.SaveScene(SceneManager.GetActiveScene());

            // Some tiles alone open with the parts under which they lie, and those with every tile they shape.
            var area=StreamedWorld.Reach(world,new[]{0}); CollectionAssert.Contains(area.tiles,0); Assert.IsNotEmpty(area.parts); Assert.Less(area.parts.Length,3,"a part that is somewhere else stays closed");
            grid=StreamedWorld.Edit(world,new[]{0}); CollectionAssert.AreEqual(area.tiles,StreamedWorld.Editing(world)); Assert.AreEqual(area.tiles.Length,Object.FindObjectsByType<Terrain>(FindObjectsSortMode.None).Length);
            Assert.AreEqual(2+area.parts.Length,SceneManager.sceneCount); Assert.IsTrue(area.parts.All(p=>SceneManager.GetSceneByPath(p).isLoaded)); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world));
            var others=Enumerable.Range(0,4).Except(area.tiles).ToDictionary(i=>i,i=>AssetDatabase.GetAssetDependencyHash(world.tiles[i].scene));
            // Something put into the network by hand comes out in the tile below it.
            var opened=SceneManager.GetSceneByPath(area.parts[0]); var network=CityImporter.ArcadeNetworks(opened)[0]; var mark=new GameObject("mark"); mark.transform.SetParent(network.transform,true);
            mark.transform.position=world.transform.position+new Vector3(100,150,Side-100); EditorSceneManager.MarkSceneDirty(opened); Assert.AreEqual(TilesAre.Older,StreamedWorld.State(world));
            EditorSceneManager.SaveScene(opened); Cancelled("split",()=>StreamedWorld.Update(world)); Assert.AreEqual(TilesAre.Older,StreamedWorld.State(world)); CollectionAssert.IsSupersetOf(StreamedWorld.Behind(world),area.tiles);
            world=StreamedWorld.Update(world); Assert.AreEqual(1,SceneManager.sceneCount,"the parts close too"); Assert.AreEqual(TilesAre.Current,StreamedWorld.State(world));
            var first=EditorSceneManager.OpenScene(world.tiles[0].scene,OpenSceneMode.Additive); Assert.IsTrue(first.GetRootGameObjects().Single().GetComponentsInChildren<Transform>(true).Any(t=>t.name=="mark")); EditorSceneManager.CloseScene(first,true);
            Look(world,null);
            Debug.Log($"WORLDS area tiles {string.Join(",",area.tiles)} parts {area.parts.Length} untouched {others.Count(o=>AssetDatabase.GetAssetDependencyHash(world.tiles[o.Key].scene)==o.Value)} of {others.Count}");
        }

        void Look(TerrainStreamer world,float[] heights)
        {
            var open=world.tiles.Select(t=>EditorSceneManager.OpenScene(t.scene,OpenSceneMode.Additive)).ToArray();
            foreach(var scene in open)
            {
                var root=scene.GetRootGameObjects().Single().GetComponent<StreamedTile>();
                Assert.IsNotEmpty(root.content); Assert.IsTrue(root.own.OfType<Mesh>().Any());
                foreach(var item in root.content) { Assert.IsFalse(item.activeSelf); item.SetActive(true); }
                foreach(var filter in root.GetComponentsInChildren<MeshFilter>(true))
                {
                    Assert.IsTrue(filter.sharedMesh,filter.name); Assert.IsTrue(EditorUtility.IsPersistent(filter.sharedMesh)); Assert.IsFalse(filter.sharedMesh.isReadable);
                    foreach(var material in filter.GetComponent<Renderer>().sharedMaterials) Assert.IsTrue(material && EditorUtility.IsPersistent(material),filter.name);
                }
                var solid=root.GetComponentInChildren<CityColliders>(); Assert.IsTrue(solid); Assert.IsTrue(root.GetComponentsInChildren<MeshCollider>().All(c=>!c.enabled),"solid only near the players");
                foreach(var body in root.GetComponentsInChildren<MeshCollider>()) body.enabled=true;
            }
            // A picture that leaves the memory takes the materials that show it along, in every tile.
            var tiles=open.Select(s=>s.GetRootGameObjects().Single().GetComponent<StreamedTile>()).ToArray(); var leaving=new HashSet<Object>(tiles.SelectMany(t=>t.own).OfType<Texture>()); int shown=0;
            foreach(var tile in tiles) foreach(var material in tile.GetComponentsInChildren<Renderer>(true).SelectMany(r=>r.sharedMaterials).Distinct())
                foreach(var picture in material.GetTexturePropertyNameIDs().Select(material.GetTexture).Where(t=>t && leaving.Contains(t))) { shown++; CollectionAssert.Contains(tile.own,material); CollectionAssert.Contains(tile.own,picture); }
            Assert.Greater(shown,0,"no ground behind walls to look at");
            Physics.SyncTransforms(); int i=0;
            foreach(var p in Places_()) { float at=Height(p+world.transform.position); if(heights==null) Assert.Greater(at,0,p.ToString()); else Assert.AreEqual(heights[i],at,.02f,p.ToString()); i++; }
            foreach(var scene in open) EditorSceneManager.CloseScene(scene,true);
        }
    }
}
