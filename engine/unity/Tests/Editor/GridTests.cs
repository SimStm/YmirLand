using System.Collections.Generic;
using System.IO;
using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using YmirLand.Editor;

namespace YmirLand.Tests
{
    /// <summary>Shapes, welds, paints and undoes a small grid made from a heightmap file.</summary>
    public class GridTests
    {
        TerrainGrid grid; string folder, file;

        static float Hill(float x,float z) => 40+30*Mathf.Sin(x/90)*Mathf.Cos(z/70);

        [SetUp] public void Make()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            file=Path.GetFullPath("Temp/hill.r16");
            const int n=257; var bytes=new byte[n*n*2];
            for(int y=0;y<n;y++) for(int x=0;x<n;x++)
            {   // north first, 100 m tall, 512 m wide
                int code=Mathf.RoundToInt(Hill(x*2,(n-1-y)*2)/100*65535); bytes[(y*n+x)*2]=(byte)code; bytes[(y*n+x)*2+1]=(byte)(code>>8);
            }
            File.WriteAllBytes(file,bytes);
            GridHistory.Testing=true;
            grid=HeightmapImporter.Import(file,new HeightmapImporter.Options{width=512,lowest=0,highest=100,tiles=2});
            folder=Path.GetDirectoryName(AssetDatabase.GetAssetPath(grid.tiles[0].terrainData)).Replace('\\','/');
        }

        [TearDown] public void Clean() { GridHistory.Testing=false; EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); AssetDatabase.DeleteAsset(folder); File.Delete(file); }

        float At(float x,float z)
        {
            foreach(var t in grid.tiles)
            {
                var p=new Vector3(x,0,z)+grid.transform.position-t.transform.position; float s=t.terrainData.size.x;
                if(p.x>=0 && p.z>=0 && p.x<=s && p.z<=s) return t.terrainData.GetInterpolatedHeight(p.x/s,p.z/s)+t.transform.position.y;
            }
            throw new System.Exception("outside");
        }

        [Test] public void HeightmapLandsWhereItShould()
        {
            Assert.AreEqual(4,grid.tiles.Length);
            Assert.AreEqual(129,grid.tiles[0].terrainData.heightmapResolution);
            foreach(var p in new[]{new Vector2(0,0),new Vector2(100,40),new Vector2(256,256),new Vector2(400,300),new Vector2(512,512)}) Assert.AreEqual(Hill(p.x,p.y),At(p.x,p.y),.05f,p.ToString());
            Assert.AreEqual(0,GridHeights.Check(grid).worst);
        }

        [Test] public void AMoveFadesAndLeavesTheOtherTiles()
        {
            GridHeights.Move(grid,new[]{0},200,60);     // north west, above the range the terrain had
            Assert.AreEqual(Hill(60,460)+200,At(60,460),.1f);
            Assert.AreEqual(Hill(256,460),At(256,460),.1f,"border");
            Assert.AreEqual(Hill(400,100),At(400,100),.1f,"other tile");
            Assert.AreEqual(0,GridHeights.Check(grid).worst);
        }

        [Test] public void SmoothHasNoSeam()
        {
            GridHeights.Smooth(grid,new[]{0,1,2,3},20,1,60);
            Assert.AreEqual(0,GridHeights.Check(grid).worst);
            Assert.AreEqual(Hill(256,200),At(256,200),3f);
            Assert.Less(Mathf.Abs(At(140,0)-40),Mathf.Abs(Hill(140,0)-40),"hills get lower");
        }

        [Test] public void WeldJoinsACrack()
        {
            var data=grid.tiles[1].terrainData; int n=data.heightmapResolution;
            var h=data.GetHeights(0,0,n,n); for(int y=0;y<n;y++) for(int x=0;x<n;x++) h[y,x]=Mathf.Min(1,h[y,x]+.05f); data.SetHeights(0,0,h);
            Assert.Greater(GridHeights.Check(grid).worst,1);
            float before=At(450,450);
            Assert.Greater(GridHeights.Weld(grid,20),0);
            Assert.AreEqual(0,GridHeights.Check(grid).worst);
            Assert.AreEqual(before,At(450,450),.02f,"far from the seam nothing moves");
            Assert.AreEqual(0,GridHeights.Weld(grid,20));
        }

        [Test] public void UndoBringsHeightsAndRangeBack()
        {
            float before=At(60,460), y=grid.transform.position.y, tall=grid.tiles[0].terrainData.size.y;
            GridHeights.Move(grid,new[]{0,1,2,3},-500,60);
            Undo.FlushUndoRecordObjects();
            Assert.AreEqual(before-500,At(60,460),.2f);
            Undo.PerformUndo();
            Assert.AreEqual(before,At(60,460),.02f); Assert.AreEqual(y,grid.transform.position.y); Assert.AreEqual(tall,grid.tiles[0].terrainData.size.y);
            Undo.PerformRedo();
            Assert.AreEqual(before-500,At(60,460),.2f);
        }

        LandMap Land()
        {
            // West is forest, east is sand. A square of water in the north east.
            string home=Path.GetFullPath("Temp/land"); Directory.CreateDirectory(home+"/tiles");
            try
            {
                for(int row=0;row<2;row++) for(int c=0;c<2;c++)
                {
                    var t=new Texture2D(65,65,TextureFormat.R8,false,true); var raw=new byte[65*65];
                    for(int i=0;i<raw.Length;i++) raw[i]=(byte)(c==0?8:row==0 && i%65>40?1:2);
                    t.LoadRawTextureData(raw); File.WriteAllBytes($"{home}/tiles/{c}_{row}.land.png",t.EncodeToPNG()); Object.DestroyImmediate(t);
                }
                File.WriteAllText(home+"/land.json","{\"version\":1,\"resolution\":65,\"rowOrder\":\"north-to-south\",\"source\":\"test\",\"credit\":\"test\",\"classes\":[{\"id\":1,\"name\":\"water\",\"color\":\"#0000ff\"},{\"id\":2,\"name\":\"sand\",\"color\":\"#ffff00\"},{\"id\":8,\"name\":\"tree\",\"color\":\"#008000\"}]}");
                return LandMap.Import(home+"/terrain.json",folder,2,2);
            }
            finally { Directory.Delete(home,true); }
        }

        static float Weight(Terrain tile,string layer,float u,float v)
        {
            var data=tile.terrainData; int m=data.alphamapResolution;
            var maps=data.GetAlphamaps((int)(u*(m-1)),(int)(v*(m-1)),1,1);
            float sum=0; for(int i=0;i<data.terrainLayers.Length;i++) if(data.terrainLayers[i].name.Contains(layer)) sum+=maps[0,0,i];
            return sum;
        }

        [Test] public void ClassesPaintTheirTextures()
        {
            Assert.IsNotNull(Land());
            var set=GroundSet.Of(grid); set.spacing=2; set.border=4; set.ragged=0;
            GroundPainter.Paint(grid,set);
            Assert.Greater(Weight(grid.tiles[0],"forest",.3f,.5f),.95f);
            Assert.Greater(Weight(grid.tiles[3],"sand",.7f,.5f),.95f);
            Assert.Less(GridHeights.Check(grid).paint,.02f);
        }

        [TestCase(50)] [TestCase(8200)] [TestCase(23000)] public void RoadsOfAnyLengthAreLevelled(float length)
        {
            var line=new System.Collections.Generic.List<Vector3>(); for(int i=0;i<=100;i++) line.Add(new Vector3(length*i/100,0,0));
            var heights=CityImporter.Profile(line,p=>p.x*.01f,10);
            Assert.AreEqual(101,heights.Length); Assert.AreEqual(length*.01f,heights[100],.05f); Assert.AreEqual(length*.005f,heights[50],.05f);
        }

        [Test] public void NeighboursShareTheirBorderExactly()
        {
            var wide=HeightmapImporter.Import(file,new HeightmapImporter.Options{width=8*5566.145f,lowest=0,highest=100,tiles=8});
            string home=Path.GetDirectoryName(AssetDatabase.GetAssetPath(wide.tiles[0].terrainData));
            try
            {
                for(int x=0;x<7;x++)
                {
                    var one=wide.At(x,0); double end=(double)one.transform.position.x+one.terrainData.size.x;
                    Assert.AreEqual((double)wide.At(x+1,0).transform.position.x,end,0,"column "+x);
                    Assert.AreEqual((float)end,one.transform.position.x+one.terrainData.size.x);
                }
                Assert.AreEqual(5566.145f,wide.tiles[0].terrainData.size.x,.005f);
            }
            finally { AssetDatabase.DeleteAsset(home); }
        }

        [Test] public void HandPaintSurvivesAnotherRun()
        {
            Land();
            var set=GroundSet.Of(grid); set.spacing=2; set.border=4; set.ragged=0;
            GroundPainter.Paint(grid,set);
            var data=grid.tiles[0].terrainData; int k=System.Array.FindIndex(data.terrainLayers,l=>!l.name.Contains("forest"));
            Assert.GreaterOrEqual(k,0);
            var maps=new float[16,16,data.alphamapLayers]; for(int y=0;y<16;y++) for(int x=0;x<16;x++) maps[y,x,k]=1;
            data.SetAlphamaps(32,32,maps);
            string other=data.terrainLayers[k].name;
            float kept=GroundPainter.Paint(grid,set);
            float m=data.alphamapResolution-1;
            Assert.Greater(kept,0); Assert.Greater(Weight(grid.tiles[0],other,40/m,40/m),.95f);
            Assert.Greater(Weight(grid.tiles[0],"forest",80/m,80/m),.95f);
            GroundPainter.Paint(grid,set,null,false);
            Assert.Less(Weight(grid.tiles[0],other,40/m,40/m),.05f);
        }

        [Test] public void ColoursWorkWithoutClasses()
        {
            var set=GroundSet.Of(grid);
            Assert.AreEqual(GroundSet.Source.Colours,set.source);
            GroundPainter.Paint(grid,set,new[]{0});
            Assert.Greater(grid.tiles[0].terrainData.terrainLayers.Length,1);
        }

        [Test] public void EveryPreviewDraws()
        {
            Land(); var set=GroundSet.Of(grid);
            foreach(GroundPainter.View v in System.Enum.GetValues(typeof(GroundPainter.View)))
            {
                var p=GroundPainter.Preview(grid,set,0,32,v);
                Assert.Greater(p.GetPixels32().Max(c=>c.r+c.g+c.b),0,v.ToString()); Object.DestroyImmediate(p);
            }
        }

        [Test] public void ReportFindsACrack()
        {
            Assert.IsTrue(GridReport.Of(grid).All(l=>l.good),GridReport.Text(grid));
            GridHeights.Move(grid,new[]{0,1,2,3},5,10);
            var data=grid.tiles[0].terrainData; var h=data.GetHeights(128,0,1,129); for(int i=0;i<129;i++) h[i,0]=0; data.SetHeights(128,0,h);
            Assert.IsFalse(GridReport.Of(grid).First(l=>l.name=="Borders").good);
        }

        [Test] public void AStreamedGridKeepsTilesRoadsAndName()
        {
            EditorSceneManager.SaveScene(grid.gameObject.scene,"Assets/YmirLand test.unity");
            string name=grid.name;
            // Roads: two small meshes with one material, so that they are combined.
            var roads=new GameObject("YmirLand Roads"); roads.transform.SetParent(grid.transform,false);
            var material=new Material(Shader.Find("Hidden/InternalErrorShader"));
            AssetDatabase.CreateAsset(material,folder+"/road.mat");
            for(int i=0;i<2;i++)
            {
                var q=GameObject.CreatePrimitive(PrimitiveType.Quad); Object.DestroyImmediate(q.GetComponent<Collider>());
                q.AddComponent(System.Type.GetType("UnityEngine.Splines.SplineContainer, Unity.Splines")); q.transform.SetParent(roads.transform,false); q.transform.position=grid.tiles[0].transform.position+new Vector3(50+i*20,90,50); q.GetComponent<MeshRenderer>().sharedMaterial=material;
            }
            string made=null; var scenes=EditorBuildSettings.scenes;
            EditorBuildSettings.scenes=scenes.Append(new EditorBuildSettingsScene("Assets/Gone Streamed/Tile_0_0.unity",true)).ToArray();
            try
            {
                var world=Streaming.Build(grid); made=world.folder;
                Assert.IsFalse(EditorBuildSettings.scenes.Any(s=>s.path.StartsWith("Assets/Gone Streamed/")),"scenes of a deleted split");
                Assert.AreEqual(4,world.tiles.Length); StringAssert.Contains(name,world.name);
                var meshes=AssetDatabase.FindAssets("",new[]{made}).Select(AssetDatabase.GUIDToAssetPath).Distinct().SelectMany(p=>p.EndsWith(".unity")?new Object[0]:AssetDatabase.LoadAllAssetsAtPath(p)).OfType<Mesh>();
                Assert.IsTrue(meshes.Any(m=>m.vertexCount==8 && m.GetIndexCount(0)==12),"the combined roads keep their triangles");
            }
            finally { EditorBuildSettings.scenes=scenes; EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); if(made!=null) AssetDatabase.DeleteAsset(made); AssetDatabase.DeleteAsset("Assets/YmirLand test.unity"); }
        }
    }
}
