using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    public static partial class CityImporter
    {
        sealed partial class Facades
        {
            readonly string output,sourcePath;
            readonly Material basis;
            readonly Dictionary<string,MeshFilter> modules=new Dictionary<string,MeshFilter>();
            readonly Dictionary<MeshFilter,string[]> slotNames=new Dictionary<MeshFilter,string[]>();
            readonly Dictionary<string,Material> palette=new Dictionary<string,Material>();

            readonly Dictionary<Mesh,Mesh> slim=new Dictionary<Mesh,Mesh>();
            readonly Neighbours neighbours;

            public Facades(string folder,Material material,string path,Neighbours around)
            {
                neighbours=around;
                output=folder;
                sourcePath=path;
                basis=material;
            }

            const int MostBays=5000;   // window modules in one building
            readonly List<string> plain=new List<string>();

            /// <summary>Says which buildings were too large for modules.</summary>
            public void Report()
            {
                if(plain.Count>0) Debug.Log($"YmirLand: {plain.Count} very large buildings have painted windows instead of modules: {string.Join(", ",plain.GetRange(0,Mathf.Min(10,plain.Count)))}");
            }

            /// <summary>Frees the working meshes; the saved ones are combined copies.</summary>
            public void Dispose() { foreach(var mesh in slim.Values) UnityEngine.Object.DestroyImmediate(mesh); slim.Clear(); }

            MeshFilter Module(string style,string type,bool simple=false)
            {
                string key=style+"_"+type+(type.StartsWith("roof_")?"_12000_L":"_3000_L")+(simple?1:0);
                if(!modules.ContainsKey(key))
                {
                    // A kit in the project (your own modules) wins over the one in this package.
                    var model=AssetDatabase.LoadAssetAtPath<GameObject>(Places.Output+"/Kit/"+style+"/kit.fbx");
                    if(!model) model=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/YmirLandKit/"+style+"/kit.fbx");   // its folder before 1.2.0
                    if(!model) model=AssetDatabase.LoadAssetAtPath<GameObject>(Places.Package+"Kit/"+style+"/kit.fbx");
                    if(!model) throw new InvalidDataException("Building modules not found: "+style+". Reinstall the YmirLand package.");
                    foreach(var f in model.GetComponentsInChildren<MeshFilter>()) modules[f.name]=f;
                }
                if(!modules.TryGetValue(key,out var result)) throw new InvalidDataException("Missing module "+key);
                return result;
            }

            /// <summary>Material names of a module, read once: a district asks for them a million times.</summary>
            string[] Slots(MeshFilter module)
            {
                if(!slotNames.TryGetValue(module,out var names))
                    slotNames[module]=names=Array.ConvertAll(module.GetComponent<MeshRenderer>().sharedMaterials,m=>m.name);
                return names;
            }

            public Material Finish(string slot)
            {
                if(palette.TryGetValue(slot,out var result)) return result;
                string hex=slot.Contains("interior")?"2B2724":slot.Contains("roof")?"984A32":slot.Contains("glass")?"35596B":slot.Contains("brick")?"A8664F":
                    slot.Contains("door")?"70503D":slot.Contains("metal")?"717C86":
                    slot.Contains("frame")?"37434F":slot.Contains("concrete")?"BBB6AD":"E4DAC5";
                ColorUtility.TryParseHtmlString("#"+hex,out var color);
                result=SurfaceMaterial(sourcePath,output,basis,slot,color);
                palette.Add(slot,result);
                return result;
            }

            /// <summary>Roof rectangles: roof_frames (pieces of an orthogonal footprint), roof_frame (the footprint's rotated rectangle, written for near-rectangular
            /// shapes) or, in older files, the footprint itself when it has exactly four corners.</summary>
            static List<float[]> Corners(Building b)
            {
                var list=new List<float[]>();
                if(b.roof_frames!=null && b.roof_frames.Length>0)
                {   // Orthogonal footprints (L, T, U) split into rectangles, one roof module each.
                    foreach(var f in b.roof_frames) { if(f?.xz==null || f.xz.Length!=8) return null; list.Add(f.xz); }
                    return list;
                }
                if(b.roof_frame!=null && b.roof_frame.Length==8) list.Add(b.roof_frame);
                else if(b.rings.Length==1 && b.rings[0].xz.Length==8) list.Add(b.rings[0].xz);
                return list.Count>0?list:null;
            }

            public static float Rise(Building b,Func<double,double,Vector3> point)
            {
                var frames=Corners(b);
                if(frames==null || (b.roof_shape!="gabled" && b.roof_shape!="hipped" && b.roof_shape!="skillion")) return 0;
                foreach(var v in frames) if(!Rectangle(v,point)) return 0;
                return Mathf.Min(b.roof_height>0?b.roof_height:2.5f,(b.height-b.min_height)*.4f);
            }

            static bool Rectangle(float[] v,Func<double,double,Vector3> point)
            {
                var edges=new Vector3[4];
                for(int i=0;i<4;i++)
                {
                    int j=2*i,k=(j+2)%8;
                    edges[i]=point(v[k],v[k+1])-point(v[j],v[j+1]);
                    if(edges[i].magnitude<1) return false;
                }
                return (edges[0]+edges[2]).magnitude<=.02f &&
                    Mathf.Abs(Vector3.Dot(edges[0].normalized,edges[1].normalized))<=.001f;
            }

            static readonly string[] Walls={"facade_brick_red","facade_concrete","facade_plaster_light","facade_glass_curtain","industrial_metal_siding"};
            static readonly string[] Roofs={"roof_tiles_clay","roof_shingles","roof_metal_sheet","roof_flat_gravel"};

            static string Match(string value,params (string slot,string[] words)[] table)
            {
                if(string.IsNullOrEmpty(value)) return null;
                value=value.ToLowerInvariant();
                foreach(var (slot,words) in table) foreach(var w in words) if(value.Contains(w)) return slot;
                return null;
            }

            /// <summary>Colour as "rrggbb", rounded to 1/16 per channel so similar colours share one material.</summary>
            static string Tint(string colour)
            {
                if(string.IsNullOrEmpty(colour)) return null;
                colour=colour.Trim().ToLowerInvariant().Replace("gray","grey");
                if(!ColorUtility.TryParseHtmlString(colour.StartsWith("#")||!System.Text.RegularExpressions.Regex.IsMatch(colour,@"\A[0-9a-f]{6}\z")?colour:"#"+colour,out var c)) return null;
                int Q(float v)=>Mathf.Clamp(Mathf.RoundToInt(v*15)*17,0,255);
                return $"{Q(c.r):x2}{Q(c.g):x2}{Q(c.b):x2}";
            }

            /// <summary>Kit slot for one building: building:material / roof:material pick the wall and roof finish, and
            /// building:colour / roof:colour tint light finishes (plaster, concrete, metal, roofs) as "slot__rrggbb".</summary>
            public static string Remap(string slot,Building b)
            {
                if(Array.IndexOf(Walls,slot)>=0)
                {
                    var chosen=Match(b.material,("facade_brick_red",new[]{"brick","clay"}),
                        ("facade_glass_curtain",new[]{"glass","mirror"}),
                        ("industrial_metal_siding",new[]{"metal","steel","alumin","plastic"}),
                        ("facade_concrete",new[]{"concrete","cement","stone","block"}),
                        ("facade_plaster_light",new[]{"plaster","render","stucco","wood","timber"}));
                    var tint=Tint(b.facade_color);
                    if(chosen==null && tint==null && b.paint!=null) tint=Tint(b.paint);
                    if(chosen==null && tint!=null) chosen="facade_plaster_light";   // a colour without a material: painted render
                    slot=chosen??slot;
                    if(tint!=null && slot!="facade_brick_red" && slot!="facade_glass_curtain") slot+="__"+tint;
                }
                else if(Array.IndexOf(Roofs,slot)>=0)
                {
                    if(slot!="roof_flat_gravel")
                        slot=Match(b.roof_material,("roof_tiles_clay",new[]{"tile","clay","eternit"}),
                            ("roof_metal_sheet",new[]{"metal","copper","zinc","tin","steel","solar"}),
                            ("roof_shingles",new[]{"slate","shingle","asphalt","tar","bitumen","wood"}))??slot;
                    var tint=Tint(b.roof_color)??Seen(b.roof_photo);
                    if(tint==null && slot=="roof_flat_gravel" && string.IsNullOrEmpty(b.roof_material))
                    {   // Nobody knows this roof: quiet greys and sands, so a district is not one white sheet.
                        string pick=FlatRoofs[Hash(b.id)/7%FlatRoofs.Length];
                        if(pick!="") tint=Tint(pick);
                    }
                    if(tint!=null) slot+="__"+tint;
                }
                return slot;
            }

            /// <summary>Stable choice of lit windows: a hash of building, wall, floor and bay against LitWindows.</summary>
            static bool Lit(int id,int wall,int floor,int bay,string type)
            {
                float share=LitWindows;
                if(share<=0) return false;
                if(type=="storefront") share=Mathf.Min(1,share*2);   // shops stay lit more often
                unchecked
                {
                    uint h=(uint)id*0x9E3779B1u ^ (uint)wall*0x85EBCA77u ^ (uint)floor*0xC2B2AE3Du ^ (uint)bay*0x27D4EB2Fu;
                    h^=h>>15; h*=0x2C1B3C6Du; h^=h>>12; h*=0x297A2D39u; h^=h>>15;
                    return (h&0xFFFF)/65536f<share;
                }
            }

            static readonly string[] FlatRoofs={"","#dddddd","#bbbbbb","#ccbbaa","#999999","#aa9988"};

            /// <summary>Tint from the roof's median colour in the aerial photo. The photo shows the finished colour and a
            /// tint multiplies a texture of middle brightness, so it is brightened. Haze and sky light give grey roofs a
            /// blue cast, so a weak colour counts as grey and a strong one is softened. Steps of a tenth keep the number of
            /// materials low.</summary>
            static string Seen(string colour)
            {
                if(string.IsNullOrEmpty(colour) || !ColorUtility.TryParseHtmlString(colour,out var c)) return null;
                float mean=(c.r+c.g+c.b)/3, keep=c.maxColorComponent-Mathf.Min(c.r,c.g,c.b)<0.12f?0:0.6f;
                int Q(float v)=>Mathf.RoundToInt(Mathf.Clamp(Mathf.Round((mean+(v-mean)*keep)*13.5f),3,10)*25.5f);
                return $"{Q(c.r):x2}{Q(c.g):x2}{Q(c.b):x2}";
            }

            static uint Hash(string id)
            {
                uint h=17;
                foreach(char c in id) h=unchecked(h*31+c);
                return h^h>>15;
            }

            static readonly string[] Paints={"#f0e6cc","#ddd6c8","#c8d2d6","#d9c4a6","#c4ceb8","#dcb9a6"};

            static float Area(Building b,Func<double,double,Vector3> point)
            {
                var v=b.rings[0].xz;
                float area=0;
                var last=point(v[v.Length-2],v[v.Length-1]);
                for(int i=0;i<v.Length;i+=2) { var p=point(v[i],v[i+1]); area+=(last.x*p.z-p.x*last.z)/2; last=p; }
                return Mathf.Abs(area);
            }

            static readonly string[] Homes={"yes","house","detached","terrace","semidetached_house","bungalow","cabin"};

            /// <summary>Gives a house without any roof tag a gabled roof, when its footprint has a roof frame.</summary>
            public static void Pitch(Building b,Func<double,double,Vector3> point)
            {
                if(b.roof_source=="none" && !b.part && b.min_height<=0 && Array.IndexOf(Homes,b.use)>=0 && Floors(b)<=4 && Area(b,point)<=250)
                    b.roof_shape="gabled";
            }

            /// <summary>Most mapped footprints are only building=yes. Size separates homes from blocks of flats, and a
            /// hash of the id picks a wall colour, so a street varies and the same map always looks the same.</summary>
            static string Guess(Building b,Func<double,double,Vector3> point,int floors)
            {
                float area=Area(b,point);
                bool home=area<=250 && floors<=4;
                if(!home && area>1500 && floors<7) return "generic_fallback";   // halls, stations, large stores
                uint h=Hash(b.id);
                if(home || h%2==0) b.paint=Paints[h/2%Paints.Length];   // half of the blocks of flats keep their brick
                return home?"house":floors>=7?"residential_tower":"residential_lowrise";
            }

            public static int Floors(Building b) => Mathf.Clamp(b.levels>0?b.levels:
                Mathf.RoundToInt((b.height-b.min_height)/(b.use=="industrial"?6:3)),1,100);

            /// <summary>Kit folder for a building's use and size. May choose its paint.</summary>
            static string Style(Building b,Func<double,double,Vector3> point)
            {
                int above=Floors(b)-b.basement;
                switch(b.use)
                {
                    case "detached": case "house": case "terrace": case "semidetached_house": case "bungalow": case "cabin": return "house";
                    case "commercial": case "office": return "commercial_office";
                    case "retail": case "mixed_use": return "commercial_mixed";
                    case "warehouse": case "industrial": return "industrial";
                    case "apartments": case "residential": return above>=7?"residential_tower":"residential_lowrise";
                    case "yes" when !b.part: return Guess(b,point,above);
                    default: return "generic_fallback";
                }
            }

            /// <param name="ground">Terrain height at a point, relative to the building's floor.</param>
            /// <param name="floorY">Height of the building's floor.</param>
            public void Build(GameObject building,Building b,Func<double,double,Vector3> point,int id,float rise,Func<Vector3,float> ground,float floorY)
            {
                bool full=FullFacades;
                float height=b.height-b.min_height;
                int floors=Floors(b);
                float storey=height/floors;
                string style=Style(b,point);
                var batches=new Dictionary<string,List<CombineInstance>>();
                var remapped=new Dictionary<string,string>();
                int door=b.entrance_edge;
                int bays=0;
                foreach(var ring in b.rings)
                    for(int i=0,j=ring.xz.Length-2;i<ring.xz.Length;j=i,i+=2)
                        bays+=floors*Mathf.Max(1,Mathf.RoundToInt((point(ring.xz[j],ring.xz[j+1])-point(ring.xz[i],ring.xz[i+1])).magnitude/3));
                bool huge=bays>MostBays;   // the mass behind the facade has windows drawn on it: enough for a giant
                if(huge) plain.Add(b.id);
                foreach(var ring in huge?new Ring[0]:b.rings)
                {
                    var v=ring.xz;
                    for(int i=0;i<v.Length;i+=2)
                    {
                        int j=(i+v.Length-2)%v.Length;
                        var end=point(v[j],v[j+1]);
                        var origin=point(v[i],v[i+1]);
                        var edge=end-origin;
                        if(edge.magnitude<.5f) continue;
                        int count=Mathf.Max(1,Mathf.RoundToInt(edge.magnitude/3));
                        var inward=Vector3.Cross(edge.normalized,Vector3.up);
                        var rotation=Quaternion.LookRotation(inward);
                        for(int bay=0;bay<count;bay++)
                        {
                        // On a slope the storey that meets the ground changes along the wall: doors and shops go there.
                        int street=0; float buried=float.NegativeInfinity;
                        if(b.min_height<=0)
                        {
                            float left=ground(origin+edge*(bay/(float)count)), right=ground(origin+edge*((bay+1)/(float)count));
                            street=Mathf.Clamp(Mathf.CeilToInt((left+right)/2/storey-.25f),0,floors-1);
                            buried=Mathf.Min(left,right)-.1f;
                        }
                        var outside=origin+edge*((bay+.5f)/count);
                        float touching=neighbours.Top(b,outside-inward*.4f)-floorY, near=full?touching:Mathf.Max(touching,neighbours.Top(b,outside-inward*Gap)-floorY);
                        for(int floor=0;floor<floors;floor++)
                        {
                            if(floor<street && (floor+1)*storey<buried) continue;   // fully under the ground
                            float ceiling=b.min_height+(floor+1)*storey;
                            if(ceiling<=touching+.1f) continue;   // against a neighbour: the plain wall behind is enough
                            string type=floor==street && ring==b.rings[0] && i/2==door && bay==count/2?"wall_door":
                                floor==street && style=="commercial_mixed"?"storefront":"wall_window";
                            bool simple=!full && type=="wall_window" && (floor-street>=DetailFloors || ceiling<=near);
                            var source=Module(style,type,simple);
                            var mesh=source.sharedMesh;
                            if(!slim.TryGetValue(mesh,out var visible)) slim[mesh]=visible=Slim(mesh);
                            var scale=new Vector3(edge.magnitude/count/mesh.bounds.size.x,height/floors/mesh.bounds.size.y,1);
                            var pos=origin+edge*(bay/(float)count)-inward*.025f+Vector3.up*(b.min_height+floor*height/floors);
                            var slots=Slots(source);
                            var matrix=Matrix4x4.TRS(pos,rotation,scale);
                            for(int k=0;k<visible.subMeshCount;k++)
                            {
                                if(visible.GetIndexCount(k)==0) continue;
                                string key=slots[k];
                                if(key=="window_interior" && Lit(id,i,floor,bay,type)) key="window_interior_lit";
                                if(!remapped.TryGetValue(key,out var finish)) remapped[key]=finish=Remap(key,b);
                                key=finish;
                                if(!batches.TryGetValue(key,out var list)) batches[key]=list=new List<CombineInstance>();
                                list.Add(new CombineInstance{mesh=visible,subMeshIndex=k,transform=matrix});
                            }
                        }
                        }
                    }
                }
                var root=new GameObject(style);
                root.transform.SetParent(building.transform,false);
                if(rise>0)
                    foreach(var v in Corners(b))
                    {
                        Vector3 a=point(v[0],v[1]),c=point(v[4],v[5]);
                        var edge=point(v[2],v[3])-a;
                        var other=point(v[6],v[7])-a;
                        if(edge.magnitude<other.magnitude) (edge,other)=(other,edge);
                        var source=Module(style,"roof_"+b.roof_shape);
                        var bounds=source.sharedMesh.bounds;
                        var roof=new GameObject("roof_"+b.roof_shape,typeof(MeshFilter),typeof(MeshRenderer));
                        roof.transform.SetParent(root.transform,false);
                        roof.transform.localRotation=Quaternion.LookRotation(Vector3.Cross(edge.normalized,Vector3.up));
                        roof.transform.localScale=new Vector3(edge.magnitude/bounds.size.x,rise/bounds.size.y,other.magnitude/bounds.size.z);
                        var pivot=new Vector3(bounds.center.x,bounds.min.y,bounds.center.z);
                        roof.transform.localPosition=(a+c)/2+Vector3.up*b.height-
                            roof.transform.localRotation*Vector3.Scale(pivot,roof.transform.localScale);
                        roof.GetComponent<MeshFilter>().sharedMesh=source.sharedMesh;
                        var finishes=source.GetComponent<MeshRenderer>().sharedMaterials;
                        for(int k=0;k<finishes.Length;k++) finishes[k]=Finish(Remap(finishes[k].name,b));
                        roof.GetComponent<MeshRenderer>().sharedMaterials=finishes;
                    }
                int part=0;
                foreach(var batch in batches)
                {
                    var combined=new Mesh {indexFormat=UnityEngine.Rendering.IndexFormat.UInt32};
                    combined.CombineMeshes(batch.Value.ToArray(),true,true);
                    combined.RecalculateTangents();
                    combined.name=$"Facade_{id}_{part++}";
                    combined=Compact(combined); Keep(combined);
                    var obj=new GameObject(batch.Key,typeof(MeshFilter),typeof(MeshRenderer));
                    obj.transform.SetParent(root.transform,false);
                    obj.GetComponent<MeshFilter>().sharedMesh=combined;
                    obj.GetComponent<MeshRenderer>().sharedMaterial=Finish(batch.Key);
                }
            }
        }
    }
}
