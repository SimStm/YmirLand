// SPDX-License-Identifier: MIT
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.Rendering;

public static class CityCheck
{
    [Serializable] class Catalog { public Item[] modules; }
    [Serializable] class Item
    {
        public string style, type, file;
        public string @object;
        public string[] materials;
        public float width, height;
        public int lod, triangles;
    }
    static readonly Dictionary<string, MeshFilter> parts = new();
    static readonly Dictionary<string, Material> paints = new();
    static int bays, seams;
    static string root => Path.GetFullPath(Path.Combine(Application.dataPath,"../.."));
    static void Require(bool value, string reason)
    {
        if (!value) throw new Exception(reason);
    }
    static Material Paint(string key, Color color)
    {
        if (!paints.TryGetValue(key, out var m))
        {
            m = new Material(Shader.Find("Standard")) { name = key, color = color };
            m.SetFloat("_Glossiness", .18f);
            paints.Add(key,m);
        }
        return m;
    }
    static void Load(Item item)
    {
        var model = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/"+item.file);
        var source = model.GetComponentsInChildren<MeshFilter>().Single(f=>f.name==item.@object);
        var mesh = source.sharedMesh;
        var b = mesh.bounds;
        var info = item.@object+" "+b+" "+source.transform.localToWorldMatrix;
        Require(source.transform.localToWorldMatrix.isIdentity,info);
        Require(mesh.triangles.Length==item.triangles*3 && mesh.uv.Length==mesh.vertexCount,info);
        var slots = source.GetComponent<Renderer>().sharedMaterials.Select(m=>m.name).ToArray();
        Require(slots.SequenceEqual(item.materials),info+string.Join(",",slots));
        Require(Mathf.Abs(b.min.y)<.001f && Mathf.Abs(b.max.y-item.height)<.001f,info);
        if (!item.type.StartsWith("roof_") && !new[]{"villa","cottage","townhouse"}.Contains(item.type))
        {
            Require(Mathf.Abs(b.min.x)<.001f && Mathf.Abs(b.max.x-item.width)<.001f,info);
            var vertices = mesh.vertices;
            var normals = mesh.normals;
            Require(Enumerable.Range(0,vertices.Length).Any(i=>Mathf.Abs(vertices[i].z)<.001f &&
                normals[i].z<-.99f),info);
            if(item.type=="wall_window") Require(b.min.z<-.02f && Mathf.Abs(b.max.z-.14f)<.001f,info);
        }
        if(item.lod==0) parts.Add(item.@object,source);
    }
    static GameObject Place(string style,string type,float width,Vector3 pos,Quaternion rot)
    {
        var f=parts[$"{style}_{type}_{Mathf.RoundToInt(width*1000)}_L0"];
        var g=new GameObject(f.name);
        g.transform.SetPositionAndRotation(pos,rot);
        g.AddComponent<MeshFilter>().sharedMesh=f.sharedMesh;
        g.AddComponent<MeshRenderer>().sharedMaterials=f.GetComponent<Renderer>().sharedMaterials
            .Select(m=>Paint(m.name,m.color)).ToArray();
        return g;
    }
    static void Block(Vector3 center,Vector3 size,string color)
    {
        ColorUtility.TryParseHtmlString("#"+color,out var c);
        var g=GameObject.CreatePrimitive(PrimitiveType.Cube);
        g.transform.position=center;
        g.transform.localScale=size;
        g.GetComponent<Renderer>().sharedMaterial=Paint(color,c);
    }
    static Vector3 P(float x,float z) => new Vector3(x,0,z);
    static void Building(string style,int floors,float x,float z,params Vector3[] shape)
    {
        if(shape.Length==0) shape=new[]{P(0,0),P(12,0),P(12,9),P(0,9)};
        float y=0;
        for(int level=0;level<floors;level++)
        {
            bool shop=level==0 && style.StartsWith("commercial");
            float h=shop || style=="commercial_office" ? 3.6f : style=="industrial" ? 6 : 3;
            for(int i=0;i<shape.Length;i++)
            {
                var start=P(x,z)+shape[i]+Vector3.up*y;
                var end=P(x,z)+shape[(i+1)%shape.Length]+Vector3.up*y;
                var delta=end-start;
                var rot=Quaternion.FromToRotation(Vector3.right,delta.normalized);
                if(delta.normalized.x<-.9999f) rot=Quaternion.Euler(0,180,0);
                var cursor=start;
                for(float left=delta.magnitude;left>.001f;)
                {
                    bool entry=i==0 && level==0 && cursor==start;
                    float w=entry && style=="industrial" ? 6 : left>=2.999f ? 3 : 1.5f;
                    string type=shop ? "storefront" : entry ? "wall_door" :
                        level>0 && style=="residential_lowrise" && i==0 ? "balcony" :
                        i==1 && cursor==start ? "wall_plain" : "wall_window";
                    var g=Place(style,type,w,cursor,rot);
                    var b=g.GetComponent<MeshFilter>().sharedMesh.bounds;
                    Require(Mathf.Abs(b.size.y-h)<.001f && Mathf.Abs(b.min.x)<.001f,"Grid "+g.name);
                    cursor=g.transform.TransformPoint(Vector3.right*b.max.x);
                    left-=w;
                    bays++;
                }
                Require(Vector3.Distance(cursor,end)<.001f,"Edge "+style+" "+i);
                seams++;
            }
            y+=h;
        }
        if(shape.Length==4)
            Place(style,style=="industrial"?"roof_gabled":"roof_flat",12,new Vector3(x,y,z),Quaternion.identity);
        else if(shape.Length==6)
        {
            Block(new Vector3(x+9,y+.1f,z+4.5f),new Vector3(18,.2f,9),"a8a294");
            Block(new Vector3(x+4.5f,y+.1f,z+12),new Vector3(9,.2f,6),"a8a294");
        }
        else
        {
            var mesh=new Mesh { vertices=shape, triangles=new[]{0,2,1,0,3,2,0,4,3} };
            mesh.RecalculateNormals();
            var cap=new GameObject("Clipped roof");
            cap.transform.position=new Vector3(x,y,z);
            cap.AddComponent<MeshFilter>().sharedMesh=mesh;
            cap.AddComponent<MeshRenderer>().sharedMaterial=Paint("a8a294",Color.gray);
        }
    }
    public static void Run()
    {
        int errors = 0;
        Application.logMessageReceived += (_, _, type) => {
            if (type == LogType.Error || type == LogType.Exception || type == LogType.Assert) errors++;
        };
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        var items=JsonUtility.FromJson<Catalog>(File.ReadAllText(Path.Combine(root,"kit.json"))).modules;
        foreach(var item in items) Load(item);
        Building("commercial_office",12,-26,12);
        Building("residential_tower",30,-5,15);
        Building("generic_fallback",7,14,13,P(0,0),P(12,0),P(16.5f,6),P(16.5f,12),P(0,12));
        Building("commercial_mixed",5,-25,-6,P(0,0),P(18,0),P(18,9),P(9,9),P(9,15),P(0,15));
        Building("residential_lowrise",4,-3,-6);
        Building("industrial",1,15,-6);
        var villa=items.Single(m=>m.type=="villa");
        Place("house","villa",villa.width,P(31,-6),Quaternion.identity);
        Block(P(0,0)-Vector3.up*.6f,new Vector3(600,1,600),"546954");
        Block(P(0,9)-Vector3.up*.05f,new Vector3(98,.1f,34),"aca49b");
        Block(P(0,-13)-Vector3.up*.08f,new Vector3(600,.12f,10),"424955");
        for(int i=-24;i<=24;i++) Block(P(i*5,-13)-Vector3.up*.012f,new Vector3(2,.01f,.15f),"fff0ba");
        var light=new GameObject("Sun").AddComponent<Light>();
        light.type=LightType.Directional;
        light.transform.rotation=Quaternion.Euler(43,-32,0);
        light.intensity=.82f;
        light.shadows=LightShadows.Soft;
        QualitySettings.shadows=ShadowQuality.All;
        QualitySettings.shadowDistance=250;
        RenderSettings.ambientMode=AmbientMode.Flat;
        RenderSettings.ambientLight=new Color(.43f,.47f,.55f);
        var camera=new GameObject("Street").AddComponent<Camera>();
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.backgroundColor=new Color(.63f,.8f,.92f);
        camera.transform.position=new Vector3(46,37,-94);
        camera.transform.LookAt(new Vector3(2,38,5));
        camera.fieldOfView=57;
        var rt=new RenderTexture(1920,1920,24){antiAliasing=4};
        camera.targetTexture=rt;
        camera.Render();
        RenderTexture.active=rt;
        var tex=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
        tex.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
        tex.Apply();
        File.WriteAllBytes(Path.Combine(root,"unity-street.png"),tex.EncodeToPNG());
        RenderTexture.active=null;
        camera.targetTexture=null;
        rt.Release();
        Require(errors==0,"Console errors: "+errors);
        Debug.Log($"CITY PASS {items.Length} imports {bays} bays {seams} closed edges {errors} console errors");
    }
}

