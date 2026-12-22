using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using YmirLand;
using YmirLand.Editor;

public static class WorldGridCheck
{
    static TerrainGrid Load(string cell)
    {
        var path=Path.GetFullPath(Path.Combine(Application.dataPath,"../../"+cell+"/unity/terrain.json"));
        return TerrainImporter.Import(path);
    }

    static void Verify(TerrainGrid g)
    {
        if (!g || !g.east || !g.south || g.east.west!=g || g.south.north!=g ||
            g.east.transform.position-g.transform.position!=new Vector3(2048,0,0) ||
            g.south.transform.position-g.transform.position!=new Vector3(0,0,-2048))
            throw new Exception("World positions or references");
        for(int i=0;i<2;i++)
        {
            var a=g.At(1,i);
            var b=g.east.At(0,i);
            var c=g.At(i,1);
            var d=g.south.At(i,0);
            if(a.rightNeighbor!=b || b.leftNeighbor!=a || c.bottomNeighbor!=d || d.topNeighbor!=c)
                throw new Exception("World neighbors");
            for(int k=0;k<257;k++)
                if(a.terrainData.GetHeight(256,k)!=b.terrainData.GetHeight(0,k) ||
                   c.terrainData.GetHeight(k,0)!=d.terrainData.GetHeight(k,256))
                    throw new Exception("Border height");
        }
    }

    static void Render(string path)
    {
        var sun = new GameObject("Sun").AddComponent<Light>();
        sun.type = LightType.Directional;
        sun.transform.rotation = Quaternion.Euler(38, 135, 0);
        sun.intensity = 1.15f;
        RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
        RenderSettings.ambientLight = new Color(.43f, .5f, .59f);
        var cam = new GameObject("Camera").AddComponent<Camera>();
        cam.orthographic = true;
        cam.orthographicSize = 2730;
        cam.nearClipPlane = 1;
        cam.farClipPlane = 18000;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(.06f,.095f,.14f);
        cam.transform.position = new Vector3(6500, 5600, -7000);
        cam.transform.LookAt(new Vector3(1840, 480, -1780));
        var target = new RenderTexture(1600,1000,24);
        cam.targetTexture = target;
        cam.Render();
        RenderTexture.active = target;
        var image = new Texture2D(1600,1000,TextureFormat.RGB24,false);
        image.ReadPixels(new Rect(0,0,1600,1000),0,0);
        image.Apply();
        File.WriteAllBytes(path, image.EncodeToPNG());
        RenderTexture.active=null;
        cam.targetTexture=null;
        target.Release();
    }

    /// <summary>Renders only the Center cell with the YmirLand preview camera (FOV 38, same direction and
    /// distance relative to the terrain's bounding sphere) so both views can be compared side by side.</summary>
    public static void Compare()
    {
        EditorSceneManager.OpenScene("Assets/WorldCheck.unity");
        TerrainGrid center=null;
        foreach(var grid in UnityEngine.Object.FindObjectsByType<TerrainGrid>(FindObjectsSortMode.None))
            if(grid.east && grid.south) center=grid; else grid.gameObject.SetActive(false);
        if(!center) throw new Exception("Center cell missing");
        var bounds=new Bounds(center.At(0,0).transform.position,Vector3.zero);
        foreach(var t in center.tiles)
        {
            bounds.Encapsulate(t.transform.position);
            bounds.Encapsulate(t.transform.position+new Vector3(t.terrainData.size.x,t.terrainData.bounds.max.y,t.terrainData.size.z));
        }
        float half=bounds.extents.x, top=bounds.max.y;
        var target=new Vector3(bounds.center.x,top/2,bounds.center.z);
        float radius=Mathf.Sqrt(2*half*half+top*top/4);
        // three.js (x, y, z) with +z south becomes Unity (x, y, -z); offset from Editor.tsx cameraState.
        var offset=new Vector3(1.78f,1.53f,-2.30f)*(2.6f/3.28f);
        // Same light as the editor preview: view.light 315, view.angle 42, warm sun and a sky/ground ambient.
        float a=315*Mathf.Deg2Rad, e=42*Mathf.Deg2Rad;
        var toSun=new Vector3(Mathf.Sin(a)*Mathf.Cos(e),Mathf.Sin(e),Mathf.Cos(a)*Mathf.Cos(e));
        var sun=new GameObject("Sun").AddComponent<Light>();
        sun.type=LightType.Directional;
        sun.transform.rotation=Quaternion.LookRotation(-toSun);
        sun.color=new Color(1f,.93f,.81f);
        sun.intensity=1.35f;
        sun.shadows=LightShadows.Soft;
        RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=new Color(.85f,.94f,1f)*.62f;
        RenderSettings.ambientEquatorColor=new Color(.6f,.68f,.75f)*.62f;
        RenderSettings.ambientGroundColor=new Color(.44f,.52f,.59f)*.62f;
        var cam=new GameObject("Camera").AddComponent<Camera>();
        cam.fieldOfView=38;
        cam.nearClipPlane=1;
        cam.farClipPlane=40000;
        cam.clearFlags=CameraClearFlags.SolidColor;
        cam.backgroundColor=new Color(.11f,.12f,.14f);
        cam.transform.position=target+offset*radius;
        cam.transform.LookAt(target);
        int w=1728,h=702;
        var rt=new RenderTexture(w,h,24);
        cam.targetTexture=rt;
        cam.Render();
        RenderTexture.active=rt;
        var image=new Texture2D(w,h,TextureFormat.RGB24,false);
        image.ReadPixels(new Rect(0,0,w,h),0,0);
        image.Apply();
        File.WriteAllBytes(Path.GetFullPath(Path.Combine(Application.dataPath,"../../Compare.png")),image.EncodeToPNG());
        RenderTexture.active=null;
        cam.targetTexture=null;
        rt.Release();
        Debug.Log("YMIR_WORLD_COMPARE top="+top+" half="+half+" radius="+radius);
    }

    public static void Run()
    {
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        var g=Load("Center");
        var east=Load("East");
        var south=Load("South");
        var grids=new[]{east,g,south};
        int old=east.cellX;
        east.cellX=g.cellX;
        try { TerrainImporter.Join(grids,g); throw new Exception("Accepted duplicate"); }
        catch(InvalidDataException) { east.cellX=old; }
        TerrainImporter.Join(grids,g);
        Verify(g);
        const string path="Assets/WorldCheck.unity";
        if(!EditorSceneManager.SaveScene(g.gameObject.scene,path))throw new Exception("Save failed");
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        EditorSceneManager.OpenScene(path);
        foreach(var grid in UnityEngine.Object.FindObjectsByType<TerrainGrid>(FindObjectsSortMode.None))
            if(grid.east && grid.south)
            {
                Verify(grid);
                if (SystemInfo.graphicsDeviceType != UnityEngine.Rendering.GraphicsDeviceType.Null)
                    Render(Path.GetFullPath(Path.Combine(Application.dataPath, "../../World.png")));
                Debug.Log("YMIR_WORLD_PASS 3 cells, 12 terrains, 1028 edge samples after reload");
                return;
            }
        throw new Exception("World links missing");
    }
}
