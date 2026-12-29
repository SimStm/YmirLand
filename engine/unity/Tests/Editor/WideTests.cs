using System.Globalization;
using System.IO;
using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using YmirLand.Editor;

namespace YmirLand.Tests
{
    /// <summary>A country: metres that a float no longer tells apart from the far corner of the grid.</summary>
    public class WideTests
    {
        const double Side=1600000;
        const int N=33, Tiles=16;   // tiles of 100 km, as a country has
        string folder; TerrainGrid grid; bool arcade; string[] before;

        [SetUp] public void Make()
        {
            before=Folders();
            // The package's own roads are measured here, also in a project that has Arcade Road Builder.
            arcade=CityImporter.ArcadeRoads; CityImporter.ArcadeRoads=false;
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            folder=Path.GetFullPath("Temp/wide"); Directory.CreateDirectory(folder+"/tiles");
            var flat=new byte[N*N*2]; for(int i=1;i<flat.Length;i+=2) flat[i]=128;
            var picture=new Texture2D(32,32,TextureFormat.RGB24,false); var png=picture.EncodeToPNG(); Object.DestroyImmediate(picture);
            for(int r=0;r<Tiles;r++) for(int c=0;c<Tiles;c++) { File.WriteAllBytes($"{folder}/tiles/{c}_{r}.r16",flat); File.WriteAllBytes($"{folder}/tiles/{c}_{r}.png",png); }
            File.WriteAllText(folder+"/terrain.json",$"{{\"version\":1,\"columns\":{Tiles},\"rows\":{Tiles},\"resolution\":{N},\"colorResolution\":32,\"tileSize\":{Side/Tiles},\"originX\":0,\"originZ\":0,\"baseY\":0,\"height\":1000,\"rowOrder\":\"north-to-south\",\"encoding\":\"uint16-le\",\"frameId\":\"wide\"}}");
        }

        static string[] Folders() => AssetDatabase.IsValidFolder(Places.Output)?AssetDatabase.GetSubFolders(Places.Output):new string[0];

        [TearDown] public void Clean()
        {
            CityImporter.ArcadeRoads=arcade;
            string made=grid?Path.GetDirectoryName(AssetDatabase.GetAssetPath(grid.tiles[0].terrainData)).Replace('\\','/'):null;
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            if(made!=null) AssetDatabase.DeleteAsset(made);
            foreach(var f in Folders()) if(!before.Contains(f)) AssetDatabase.DeleteAsset(f);
            Directory.Delete(folder,true);
        }

        [Test] public void ARoadFarFromTheCornerKeepsItsCentimetres()
        {
            grid=TerrainImporter.Import(folder+"/terrain.json");
            // Straight to the east, 6 m wide, 40 m long, 1,590 km from the corner and 90 km from that of its tile.
            double x=1590000.03, south=9999.97;
            string Number(double v)=>v.ToString("R",CultureInfo.InvariantCulture);
            string points=string.Join(",",Number(x),"0",Number(south),Number(x+20),"0",Number(south),Number(x+40),"0",Number(south));
            File.WriteAllText(folder+"/city.json",$"{{\"format\":\"ymirland.city\",\"version\":1,\"frame\":{{\"frame_id\":\"wide\",\"origin\":\"northwest\",\"units\":\"m\",\"width_m\":{Side},\"depth_m\":{Side}}},\"buildings\":[],\"roads\":[{{\"id\":\"r\",\"class\":\"primary\",\"surface\":\"asphalt\",\"width\":6,\"xyz\":[{points}]}}]}}");
            var root=CityImporter.Import(folder+"/city.json",grid,true);
            var item=root.GetComponentInChildren<MeshFilter>().transform;
            var tile=grid.At(15,0).transform;
            Assert.AreEqual(tile.localPosition.x,item.localPosition.x); Assert.AreEqual(tile.localPosition.z,item.localPosition.z);
            var box=item.GetComponent<MeshFilter>().sharedMesh.bounds;
            Assert.AreEqual(40,box.size.x,.02f); Assert.AreEqual(6,box.size.z,.02f);
            Assert.AreEqual(x-1500000,box.min.x,.05f);
            Assert.AreEqual(Side-south-1500000,box.center.z,.05f);
            Assert.AreEqual(500,box.center.y,1);
        }

        [Test] public void RoadsOfACountryAreJoinedByTileAndPavement()
        {
            grid=TerrainImporter.Import(folder+"/terrain.json");
            // Two roads of asphalt in the first tile, one of gravel there, and one of asphalt in the last tile.
            string Road(string id,double x,double south,string surface)=>string.Format(CultureInfo.InvariantCulture,
                "{{\"id\":\"{0}\",\"class\":\"primary\",\"surface\":\"{3}\",\"width\":6,\"xyz\":[{1},0,{2},{4},0,{2}]}}",id,x,south,surface,x+40);
            string roads=string.Join(",",Road("a",1000,1000,"asphalt"),Road("b",1000,3000,"asphalt"),Road("c",1000,5000,"gravel"),Road("d",1590000,1590000,"asphalt"));
            File.WriteAllText(folder+"/city.json",string.Format(CultureInfo.InvariantCulture,
                "{{\"format\":\"ymirland.city\",\"version\":1,\"frame\":{{\"frame_id\":\"wide\",\"origin\":\"northwest\",\"units\":\"m\",\"width_m\":{0},\"depth_m\":{0}}},\"buildings\":[],\"roads\":[{1}]}}",Side,roads));
            int before=CityImporter.Joined;
            GameObject apart, joined;
            try
            {
                CityImporter.Joined=5; apart=CityImporter.Import(folder+"/city.json",grid,true);
                CityImporter.Joined=4; joined=CityImporter.Import(folder+"/city.json",grid,true);
            }
            finally { CityImporter.Joined=before; }
            var one=apart.GetComponentsInChildren<MeshFilter>(); var all=joined.GetComponentsInChildren<MeshFilter>();
            Assert.AreEqual(4,one.Length); Assert.AreEqual(3,all.Length);
            var spline=System.Type.GetType("UnityEngine.Splines.SplineContainer, Unity.Splines");
            Assert.AreEqual(4,apart.GetComponentsInChildren(spline).Length);
            Assert.AreEqual(0,joined.GetComponentsInChildren(spline).Length);
            Assert.AreEqual(one.Sum(f=>f.sharedMesh.vertexCount),all.Sum(f=>f.sharedMesh.vertexCount));
            Assert.AreEqual(one.Sum(f=>(long)f.sharedMesh.GetIndexCount(0)),all.Sum(f=>(long)f.sharedMesh.GetIndexCount(0)));
            // Every point stays where it was.
            Vector3[] Points(MeshFilter[] filters)=>filters.SelectMany(f=>f.sharedMesh.vertices.Select(v=>f.transform.localPosition+v)).OrderBy(p=>p.x).ThenBy(p=>p.z).ToArray();
            var a=Points(one); var b=Points(all);
            for(int i=0;i<a.Length;i++) Assert.Less(Vector3.Distance(a[i],b[i]),.01f);
        }
    }
}
