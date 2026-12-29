using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using YmirLand;
using YmirLand.Editor;

/// <summary>Ground textures and street looks of the package. Run in a project next to a Fixture folder with unity/terrain.json.</summary>
public static class GroundCheck
{
    static void Check(bool ok,string label) { if(!ok) throw new Exception("Ground check failed: "+label); }

    public static void Run()
    {
        foreach(var (lat,lon,look) in new[]{(-23.55,-46.63,"Brazil"),(-22.98,-43.19,"Brazil"),(40.71,-74.0,"UnitedStates"),(35.68,139.69,"Japan"),
            (-33.86,151.21,"Australia"),(52.52,13.4,"Europe"),(38.72,-9.14,"Europe"),(51.5,-.12,"UnitedKingdom"),(43.65,-79.38,"Canada"),(-34.6,-58.4,"Plain"),(28.6,77.2,"Plain")})
            Check(CityImporter.LookOf(lat,lon).ToString()==look,$"look at {lat},{lon}: {CityImporter.LookOf(lat,lon)} instead of {look}");
        CityImporter.ArcadeLook=CityImporter.StreetLook.Japan; Check(CityImporter.LookOf(-23.55,-46.63)==CityImporter.StreetLook.Japan,"chosen look wins"); CityImporter.ArcadeLook=CityImporter.StreetLook.Automatic;

        EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects);
        foreach(var old in AssetDatabase.GetSubFolders(YmirLand.Editor.Places.Output)) if(old.StartsWith(YmirLand.Editor.Places.Output+"/Terrain")) AssetDatabase.DeleteAsset(old);
        string fixture=Environment.GetEnvironmentVariable("YMIR_FIXTURE")??Path.GetFullPath(Path.Combine(Application.dataPath,"../../Fixture"));
        var grid=TerrainImporter.Import(Path.Combine(fixture,"unity/terrain.json"));
        string pipe=GraphicsSettings.currentRenderPipeline ? GraphicsSettings.currentRenderPipeline.GetType().Name.Substring(0,4) : "BuiltIn", shots=Path.GetFullPath(Path.Combine(Application.dataPath,"../../shots"));
        Directory.CreateDirectory(shots);
        var picture=grid.tiles[0].terrainData.terrainLayers[0]; var plain=grid.tiles[0].materialTemplate;
        Shot(grid,shots+"/"+pipe+"-picture.png");
        foreach(Ground.Kind kind in Enum.GetValues(typeof(Ground.Kind)))
        {
            Ground.Dress(grid,kind);
            var layers=grid.tiles[0].terrainData.terrainLayers;
            Check(layers.Length>=1 && layers.Length<=8 && layers.All(l=>l.diffuseTexture && l.normalMapTexture && l.maskMapTexture),kind+" layers");
            Check(Ground.ShaderFits && grid.tiles.All(t=>t.materialTemplate.shader.name=="Ymir/Terrain"),"shader on every tile");
            foreach(var name in new[]{"Ymir/Terrain","Hidden/Ymir/Terrain (Add Pass)","Hidden/Ymir/Terrain (Base Map)","Hidden/Ymir/Terrain (Base Map Gen)"})
            { var bad=ShaderUtil.GetShaderMessages(Shader.Find(name)).Where(m=>m.severity==UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error).ToArray(); Check(bad.Length==0,name+": "+(bad.Length>0 ? bad[0].message : "")); }
            for(int row=0;row<grid.rows;row++) for(int x=0;x+1<grid.columns;x++)
            {
                TerrainData a=grid.At(x,row).terrainData, b=grid.At(x+1,row).terrainData; int n=a.alphamapResolution; float worst=0;
                var p=a.GetAlphamaps(n-1,0,1,n); var q=b.GetAlphamaps(0,0,1,n);
                for(int v=0;v<n;v++) for(int i=0;i<p.GetLength(2);i++) worst=Mathf.Max(worst,Mathf.Abs(p[v,0,i]-q[v,0,i]));
                Debug.Log($"YMIR_GROUND seam {x},{row} worst difference {worst:F2}"); Check(worst<.02f,"seam between tiles");
            }
            var all=grid.tiles[0].terrainData.GetAlphamaps(0,0,grid.tiles[0].terrainData.alphamapResolution,grid.tiles[0].terrainData.alphamapResolution); var share=new double[layers.Length];
            for(int v=0;v<all.GetLength(0);v++) for(int u=0;u<all.GetLength(1);u++) { double sum=0; for(int i=0;i<share.Length;i++) { share[i]+=all[v,u,i]; sum+=all[v,u,i]; } Check(Math.Abs(sum-1)<.03,"weights add to one"); }
            Debug.Log($"YMIR_GROUND {pipe} {kind}: "+string.Join(", ",layers.Select((l,i)=>$"{l.name} {share[i]/all.GetLength(0)/all.GetLength(1):P0}")));
            Shot(grid,shots+"/"+pipe+"-"+kind+".png");
        }
        Ground.Restore(grid);
        Check(grid.tiles[0].terrainData.terrainLayers.Single()==picture && grid.tiles[0].materialTemplate==plain,"back to the picture");
        var road=new GameObject("Roads"); grid.roadNetwork=road; bool stopped=false; try { Ground.Dress(grid,Ground.Kind.Town); } catch(InvalidDataException) { stopped=true; } Check(stopped,"refuses after roads");
        Debug.Log("YMIR_GROUND_PASS "+pipe);
    }

    static void Shot(TerrainGrid grid,string path)
    {
        var tile=grid.tiles[0]; var size=tile.terrainData.size; var at=tile.transform.position+new Vector3(size.x*.5f,0,size.z*.5f);
        var cam=new GameObject("Shot").AddComponent<Camera>(); cam.farClipPlane=6000; cam.fieldOfView=55; var target=new RenderTexture(960,540,24); cam.targetTexture=target; var both=new Texture2D(1920,540,TextureFormat.RGB24,false);
        for(int i=0;i<2;i++)
        {
            float back=i==0 ? 14 : size.x*.6f, up=i==0 ? 2.2f : size.x*.35f; var eye=at-new Vector3(back*.6f,0,back); eye.y=tile.SampleHeight(eye)+tile.transform.position.y+up; var look=at; look.y=tile.SampleHeight(at)+tile.transform.position.y;
            cam.transform.position=eye; cam.transform.LookAt(look); cam.Render(); cam.Render(); RenderTexture.active=target; both.ReadPixels(new Rect(0,0,960,540),i*960,0);
        }
        both.Apply(); RenderTexture.active=null; File.WriteAllBytes(path,both.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(cam.gameObject);
    }
}
