using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Splines;
using YmirLand;
using YmirLand.Editor;

/// <summary>Films a map being built in Unity by the YmirLand package, for the tutorial videos: terrain, roads,
/// buildings, trees and a flight along a street. Copied by unity_film.py into the isolated project of real_grid.py.</summary>
public static class TutorialFilm
{
    const int W=1920, H=1080, FPS=60;
    static Camera cam; static RenderTexture rt; static Texture2D img; static string root;
    static Vector3 centre; static float size, top;

    public static void Run()
    {
        ShaderUtil.allowAsyncCompilation=false;
        PlayerSettings.colorSpace=ColorSpace.Linear;
        foreach(var old in AssetDatabase.GetSubFolders(YmirLand.Editor.Places.Output))
            if(System.Text.RegularExpressions.Regex.IsMatch(old,@"\AAssets/SIMSDEV/YmirLand/(City|Roads|Terrain)( \d+)?\z")) AssetDatabase.DeleteAsset(old);
        string work=Path.GetFullPath(Path.Combine(Application.dataPath,"../..")), folder=Path.Combine(work,"Fixture"), city=Path.Combine(folder,"city.json");
        root=Path.Combine(work,"Frames");
        if(Directory.Exists(root)) Directory.Delete(root,true);
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        var grid=TerrainImporter.Import(Path.Combine(folder,"unity/terrain.json"));
        Stage(grid);
        float quick=Environment.GetEnvironmentVariable("YMIR_FILM_QUICK")=="1"?.05f:1;
        Shoot("terrain",4*quick,t=>Orbit(-150+t*26,.95f,.5f));
        CityImporter.Import(city,grid,true);
        Shoot("roads",4*quick,t=>Orbit(-124+t*18,.62f-.12f*t,.42f));
        CityImporter.Import(city,grid,false,(GameObject)null,true);
        Shoot("buildings",4.5f*quick,t=>Orbit(-106+t*22,.5f,.3f));
        var oak=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/english_oak.fbx");
        CityImporter.Import(city,grid,false,new CityImporter.TreePalette{fallback=oak,needleleaved=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/scots_pine.fbx")});
        Shoot("trees",4*quick,t=>Orbit(-84+t*20,.4f-.08f*t,.22f));
        var street=Street(grid);
        Shoot("street",7*quick,t=>Follow(street,t));
        Debug.Log("YMIR_FILM_DONE");
    }

    static void Stage(TerrainGrid grid)
    {
        Bounds all=default; bool first=true;
        foreach(var t in grid.tiles)
        {
            var b=new Bounds(t.transform.position+t.terrainData.bounds.center,t.terrainData.bounds.size);
            if(first) { all=b; first=false; } else all.Encapsulate(b);
            t.heightmapPixelError=1; t.basemapDistance=20000;
        }
        size=all.size.x; centre=all.center; top=all.max.y;
        var sun=new GameObject("Sun").AddComponent<Light>();
        sun.type=LightType.Directional; sun.shadows=LightShadows.Soft; sun.intensity=1.35f; sun.color=new Color(1f,.95f,.86f);
        sun.transform.rotation=Quaternion.Euler(42,-35,0); sun.shadowStrength=.85f;
        RenderSettings.sun=sun;
        var sky=new Material(Shader.Find("Skybox/Procedural")); sky.SetFloat("_AtmosphereThickness",.75f); sky.SetFloat("_Exposure",1.2f); sky.SetColor("_GroundColor",new Color(.66f,.74f,.82f)); sky.SetColor("_SkyTint",new Color(.45f,.5f,.55f));
        RenderSettings.skybox=sky;
        RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=new Color(.5f,.58f,.68f); RenderSettings.ambientEquatorColor=new Color(.42f,.44f,.46f); RenderSettings.ambientGroundColor=new Color(.24f,.23f,.21f);
        RenderSettings.fog=true; RenderSettings.fogMode=FogMode.Linear; RenderSettings.fogColor=new Color(.7f,.79f,.88f); RenderSettings.fogStartDistance=size*.6f; RenderSettings.fogEndDistance=size*3.2f;
        QualitySettings.shadowDistance=size*1.1f; QualitySettings.shadowCascades=4; QualitySettings.shadowResolution=UnityEngine.ShadowResolution.VeryHigh; QualitySettings.lodBias=3; QualitySettings.anisotropicFiltering=AnisotropicFiltering.ForceEnable;
        cam=new GameObject("Camera").AddComponent<Camera>(); cam.nearClipPlane=.5f; cam.farClipPlane=size*6; cam.clearFlags=CameraClearFlags.Skybox; cam.allowMSAA=true;
        rt=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){antiAliasing=4}; cam.targetTexture=rt;
        img=new Texture2D(W,H,TextureFormat.RGB24,false);
    }

    static void Orbit(float degrees,float distance,float height)
    {
        cam.fieldOfView=40;
        var side=Quaternion.Euler(0,degrees,0)*Vector3.forward*size*distance;
        cam.transform.position=new Vector3(centre.x+side.x,Mathf.Max(centre.y,top*.5f)+size*height,centre.z+side.z);
        cam.transform.LookAt(centre);
    }

    /// <summary>The longest street that crosses the middle of the map, as points one metre apart.</summary>
    static List<Vector3> Street(TerrainGrid grid)
    {
        SplineContainer best=null; float score=0;
        foreach(var c in grid.GetComponentsInChildren<SplineContainer>())
        {
            var body=c.GetComponent<MeshRenderer>();
            if(!body || !body.sharedMaterial.name.StartsWith("road_asphalt")) continue;
            float length=c.CalculateLength(), away=0;
            for(int i=0;i<=8;i++) { var p=(Vector3)c.EvaluatePosition(i/8f)-centre; away=Mathf.Max(away,Mathf.Max(Mathf.Abs(p.x),Mathf.Abs(p.z))); }
            if(away>size*.42f) continue;
            if(length>score) { score=length; best=c; }
        }
        Debug.Log("YMIR_FILM_STREET "+best.name+" "+score);
        var line=new List<Vector3>();
        int n=Mathf.Max(8,(int)score);
        for(int i=0;i<=n;i++) line.Add(best.EvaluatePosition(i/(float)n));
        if(line[0].y<line[n].y) line.Reverse();
        return line;
    }

    static void Follow(List<Vector3> line,float t)
    {
        cam.fieldOfView=58; cam.nearClipPlane=.3f;
        Vector3 At(float metres)
        {   // Averaged over 24 m, so the camera does not shake on every knot.
            var sum=Vector3.zero; int n=0;
            for(int i=-12;i<=12;i+=2) { sum+=line[Mathf.Clamp((int)(metres+i),0,line.Count-1)]; n++; }
            return sum/n;
        }
        float reach=Mathf.Min(line.Count-1,150), start=Mathf.Max(0,(line.Count-1-reach)*.4f), here=start+t*(reach-55);
        cam.transform.position=At(here)+Vector3.up*Mathf.Lerp(16,6.5f,Mathf.SmoothStep(0,1,t));
        cam.transform.LookAt(At(here+48)+Vector3.up*3);
    }

    static void Shoot(string name,float seconds,Action<float> place)
    {
        string folder=Path.Combine(root,name); Directory.CreateDirectory(folder);
        int frames=Mathf.Max(3,Mathf.RoundToInt(seconds*FPS));
        place(0); for(int i=0;i<3;i++) cam.Render();
        for(int i=0;i<frames;i++)
        {
            place(i/(float)(frames-1)); cam.Render();
            RenderTexture.active=rt; img.ReadPixels(new Rect(0,0,W,H),0,0,false);
            File.WriteAllBytes(Path.Combine(folder,i.ToString("0000")+".jpg"),img.EncodeToJPG(94));
        }
    }
}
