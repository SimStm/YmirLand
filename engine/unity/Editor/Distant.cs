using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>Second level of detail of a modular building: its plain mass, already there behind the facade, with the
    /// windows drawn on the walls by one texture. From afar it replaces every facade mesh.</summary>
    public static partial class CityImporter
    {
        const float DetailMetres=150;   // from the nearest wall, for a 60 degree camera: a storey is about 20 pixels of 1080
        const int Cells=8, Pixels=32;   // the texture holds 8 x 8 windows of 32 pixels

        /// <summary>Splits the renderers of a finished building in two levels.</summary>
        static void Levels(GameObject building)
        {
            var near=building.GetComponentsInChildren<MeshRenderer>();
            var far=Array.FindAll(near,r=>!r.GetComponent<MeshFilter>().sharedMesh.name.StartsWith("Facade_"));
            if(far.Length==near.Length) return;
            var group=building.AddComponent<LODGroup>();
            group.SetLODs(new[]{new LOD(.5f,near),new LOD(0,far)});   // the last level is never culled
            group.RecalculateBounds();
            float distance=DetailMetres+group.size/2;
            float height=Mathf.Clamp(group.size/(2*Mathf.Tan(30*Mathf.Deg2Rad)*distance),.01f,.9f);
            group.SetLODs(new[]{new LOD(height,near),new LOD(0,far)});
        }

        sealed partial class Facades
        {
            readonly Dictionary<string,Material> distant=new Dictionary<string,Material>();
            readonly Dictionary<string,(Texture2D colour,Texture2D light)> windows=new Dictionary<string,(Texture2D,Texture2D)>();
            readonly Dictionary<string,Color> averages=new Dictionary<string,Color>();

            /// <summary>Wall material for the mass of a building: its wall colour with windows. One unit of u is a bay and
            /// one of v a storey, divided by Cells.</summary>
            public Material Distant(Building b,Func<double,double,Vector3> point)
            {
                string style=Style(b,point);
                var module=Module(style,"wall_window");
                string wall=Array.Find(Slots(module),s=>Array.IndexOf(Walls,s)>=0)??"facade_plaster_light";
                string finish=Remap(wall,b), key=style+"/"+finish;
                if(distant.TryGetValue(key,out var result)) return result;
                if(!windows.TryGetValue(style,out var tile)) windows[style]=tile=Windows(style,module);
                var near=Finish(finish);
                result=new Material(basis){name="distant_"+style+"_"+finish,mainTexture=tile.colour};
                var colour=(near.mainTexture?Average(finish):Color.white)*near.color.linear;
                colour.a=1; colour=colour.gamma;
                // A glass or dark metal wall has little colour of its own: near ones shine, which this level does not.
                float dark=.4f-colour.maxColorComponent;
                if(dark>0) { colour+=new Color(dark,dark,dark,0); }
                result.color=colour;
                if(result.HasProperty("_BaseColor")) result.SetColor("_BaseColor",colour);
                if(result.HasProperty("_Glossiness")) result.SetFloat("_Glossiness",.2f);
                if(result.HasProperty("_Smoothness")) result.SetFloat("_Smoothness",.2f);
                if(tile.light)
                {
                    Glow(result,Warm);
                    if(result.HasProperty("_EmissionMap")) result.SetTexture("_EmissionMap",tile.light);
                }
                unsaved.Add((result,output+"/"+result.name+".mat"));
                distant.Add(key,result);
                return result;
            }

            /// <summary>Mean colour (linear) of a finish's texture.</summary>
            Color Average(string finish)
            {
                string plain=finish.Contains("__")?finish.Substring(0,finish.IndexOf("__")):finish;
                if(averages.TryGetValue(plain,out var mean)) return mean;
                var file=Path.Combine(Path.GetDirectoryName(sourcePath),"textures",plain,"albedo.png");
                mean=Color.white;
                var image=new Texture2D(2,2);
                if(File.Exists(file) && image.LoadImage(File.ReadAllBytes(file)))
                {
                    var pixels=image.GetPixels32();
                    int step=Mathf.Max(1,pixels.Length/9973), n=0;
                    mean=Color.clear;
                    for(int i=0;i<pixels.Length;i+=step,n++) mean+=((Color)pixels[i]).linear;
                    mean/=n;
                }
                UnityEngine.Object.DestroyImmediate(image);
                return averages[plain]=mean;
            }

            /// <summary>White wall with dark windows where the module has its glass, and the lit ones for the night.</summary>
            (Texture2D,Texture2D) Windows(string style,MeshFilter module)
            {
                var mesh=module.sharedMesh; var box=mesh.bounds; var slots=Slots(module);
                var points=mesh.vertices;
                int side=Cells*Pixels;
                var covered=new bool[Pixels*Pixels];
                for(int s=0;s<mesh.subMeshCount;s++)
                {
                    if(!slots[s].StartsWith("window_glass")) continue;
                    var triangles=mesh.GetTriangles(s);
                    for(int i=0;i<triangles.Length;i+=3)
                    {   // Panes are upright rectangles: the box around each triangle is the pane.
                        Vector2 min=Vector2.positiveInfinity, max=Vector2.negativeInfinity;
                        for(int k=i;k<i+3;k++)
                        {
                            var p=points[triangles[k]];
                            var at=new Vector2((p.x-box.min.x)/box.size.x,(p.y-box.min.y)/box.size.y)*Pixels;
                            min=Vector2.Min(min,at); max=Vector2.Max(max,at);
                        }
                        for(int y=Mathf.Max(0,Mathf.RoundToInt(min.y));y<Mathf.Min(Pixels,Mathf.RoundToInt(max.y));y++)
                            for(int x=Mathf.Max(0,Mathf.RoundToInt(min.x));x<Mathf.Min(Pixels,Mathf.RoundToInt(max.x));x++) covered[y*Pixels+x]=true;
                    }
                }
                var colour=new Color32[side*side]; var light=new Color32[side*side];
                for(int y=0;y<side;y++) for(int x=0;x<side;x++)
                {
                    int column=x/Pixels, row=y/Pixels;
                    bool glass=covered[y%Pixels*Pixels+x%Pixels];
                    // Lit rooms are dimmer than the lamp colour: near ones are seen through glass.
                    byte shade=(byte)(58+Hash("w"+column+"_"+row)%5*7);   // no two windows quite alike
                    colour[y*side+x]=glass?new Color32(shade,shade,shade,255):new Color32(255,255,255,255);
                    light[y*side+x]=glass && Lit(1,0,row,column,"wall_window")?new Color32(200,200,200,255):new Color32(0,0,0,255);
                }
                Texture2D Save(string name,Color32[] pixels)
                {
                    var texture=new Texture2D(side,side,TextureFormat.RGBA32,true){name=name,wrapMode=TextureWrapMode.Repeat,anisoLevel=8,filterMode=FilterMode.Trilinear};
                    texture.SetPixels32(pixels); texture.Apply(true);
                    Keep(texture);
                    return texture;
                }
                return (Save("Windows "+style,colour),LitWindows>0?Save("Lit windows "+style,light):null);
            }

            /// <summary>Which windows of the texture a building starts at, so neighbours do not light the same ones.</summary>
            public static Vector2 Offset(Building b) { uint h=Hash(b.id); return new Vector2(h%Cells,h/Cells%Cells); }
        }
    }
}
