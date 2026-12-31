using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using YmirLand.Editor;

namespace YmirLand.Tests
{
    /// <summary>An export of 1 x 1 km in 2 x 2 tiles, with streets every 250 m, a house in each tile and two trees, in a
    /// saved scene of its own. Everything it makes in the project goes away with it.</summary>
    sealed class SmallWorld : IDisposable
    {
        public const int Side=1024, N=129; public const string Main="Assets/YmirLand small world.unity", Model="Assets/YmirLand small tree.prefab";
        public readonly string folder, terrain;
        readonly string[] before; readonly EditorBuildSettingsScene[] scenes; readonly bool arcade;

        static string[] Folders() => AssetDatabase.GetSubFolders("Assets").Concat(AssetDatabase.IsValidFolder(Places.Output)?AssetDatabase.GetSubFolders(Places.Output):new string[0]).ToArray();

        public SmallWorld(string name="small")
        {
            before=Folders(); scenes=EditorBuildSettings.scenes; arcade=CityImporter.ArcadeRoads;
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            folder=Path.GetFullPath("Temp/"+name+" world"); Directory.CreateDirectory(folder+"/unity/tiles"); terrain=folder+"/unity/terrain.json";
            var picture=new Texture2D(32,32,TextureFormat.RGB24,false); var png=picture.EncodeToPNG(); UnityEngine.Object.DestroyImmediate(picture);
            for(int r=0;r<2;r++) for(int c=0;c<2;c++)
            {
                var h=new byte[N*N*2];
                for(int z=0;z<N;z++) for(int x=0;x<N;x++) { int v=(int)((.5f+.05f*Mathf.Sin((c*(N-1)+x)*.05f)*Mathf.Sin((r*(N-1)+z)*.05f))*65535), i=(z*N+x)*2; h[i]=(byte)v; h[i+1]=(byte)(v>>8); }
                File.WriteAllBytes($"{folder}/unity/tiles/{c}_{r}.r16",h); File.WriteAllBytes($"{folder}/unity/tiles/{c}_{r}.png",png);
            }
            File.WriteAllText(terrain,$"{{\"version\":1,\"columns\":2,\"rows\":2,\"resolution\":{N},\"colorResolution\":32,\"tileSize\":{Side/2},\"originX\":0,\"originZ\":0,\"baseY\":0,\"height\":200,\"rowOrder\":\"north-to-south\",\"encoding\":\"uint16-le\",\"frameId\":\"{name}\"}}");
            var roads=new List<string>();
            foreach(int at in new[]{150,400,650,900}) for(int k=0;k<4;k++)
            {
                int a=k==0?30:k*250-100, b=k==3?1000:k*250+150;
                foreach(string line in new[]{$"{a},0,{at},{b},0,{at}",$"{at},0,{a},{at},0,{b}"}) roads.Add($"{{\"id\":\"{roads.Count}\",\"class\":\"residential\",\"surface\":\"asphalt\",\"width\":6,\"xyz\":[{line}]}}");
            }
            var houses=new List<string>();
            foreach(int x in new[]{250,750}) foreach(int z in new[]{250,750})
                houses.Add($"{{\"id\":\"house {x} {z}\",\"render\":true,\"height\":8,\"min_height\":0,\"rings\":[{{\"xz\":[{x},{z},{x},{z+10},{x+12},{z+10},{x+12},{z}]}}],\"roof_xz\":[{x},{z},{x},{z+10},{x+12},{z+10},{x},{z},{x+12},{z+10},{x+12},{z}]}}");
            string trees="{\"id\":\"tree 1\",\"species\":\"oak\",\"leaf\":\"broadleaved\",\"x\":300,\"z\":300,\"height\":9},{\"id\":\"tree 2\",\"species\":\"\",\"leaf\":\"\",\"x\":800,\"z\":800,\"height\":7}";
            // One folder up, as an export of the page has it. In a region it is beside the terrain.
            File.WriteAllText(folder+"/city.json",$"{{\"format\":\"ymirland.city\",\"version\":1,\"frame\":{{\"frame_id\":\"{name}\",\"origin\":\"northwest\",\"units\":\"m\",\"width_m\":{Side},\"depth_m\":{Side},\"requested_bbox_4326\":[139.70,35.65,139.71,35.66]}},\"buildings\":[{string.Join(",",houses)}],\"roads\":[{string.Join(",",roads)}],\"vegetation\":{{\"instances\":[{trees}]}}}}");
            var cube=GameObject.CreatePrimitive(PrimitiveType.Cube); PrefabUtility.SaveAsPrefabAsset(cube,Model); UnityEngine.Object.DestroyImmediate(cube);
        }

        public CityImporter.TreePalette Tree => new CityImporter.TreePalette{fallback=AssetDatabase.LoadAssetAtPath<GameObject>(Model)};
        public static void Save() => EditorSceneManager.SaveScene(SceneManager.GetActiveScene(),Main);

        public void Dispose()
        {
            CityImporter.ArcadeRoads=arcade; EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            foreach(var f in Folders()) if(!before.Contains(f) && f!="Assets/SIMSDEV" && f!=Places.Output) AssetDatabase.DeleteAsset(f);
            AssetDatabase.DeleteAsset(Main); AssetDatabase.DeleteAsset(Model);
            EditorBuildSettings.scenes=scenes; Directory.Delete(folder,true);
        }
    }
}
