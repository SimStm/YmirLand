using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Splines;

namespace YmirLand.Editor
{
    public static partial class CityImporter
    {
#pragma warning disable 0649
        [Serializable] sealed class Frame
        {
            public string frame_id, origin, units;
            public double width_m, depth_m;
            public double[] requested_bbox_4326;
        }
        [Serializable] sealed class Ring { public float[] xz; }
        [Serializable] sealed class Building
        {
            public string id;
            public bool render, part;
            public Ring[] rings, roof_frames;
            public float[] roof_xz, roof_frame;
            public float height, min_height;
            public string use, roof_source, roof_shape, facade_color, material, roof_color, roof_material, roof_photo;
            public float roof_height;
            public int levels, entrance_edge;
            [NonSerialized] public string paint;   // wall colour picked for a building the map does not describe
            [NonSerialized] public int basement;   // storeys added below the mapped ones on a slope
        }
        [Serializable] sealed class Road
        {
            public string id;
            public string surface, @class;
            public int segment;
            public float width;
            public double[] xyz;   // across a country, a float has steps of twelve centimetres
            public bool tunnel, bridge;
        }
        [Serializable] sealed class Plant
        {
            public string id,species,leaf;
            public float x,z,height;
        }
        [Serializable] sealed class Vegetation { public Plant[] instances; }
        [Serializable] sealed class City
        {
            public string format;
            public int version;
            public Frame frame;
            public Building[] buildings;
            public Road[] roads;
            public Vegetation vegetation;
        }
#pragma warning restore 0649

        [MenuItem("Tools/YmirLand/Import City Buildings...")]
        static void Buildings() => Choose(false);

        [MenuItem("Tools/YmirLand/Import Road Splines...")]
        static void Roads() => Choose(true);

        [MenuItem("Tools/YmirLand/Import Modular Buildings...")]
        static void Modular() => Choose(false,true);

        static void Choose(bool roads,bool modular=false)
        {
            var grid = Selection.activeGameObject ? Selection.activeGameObject.GetComponent<TerrainGrid>() : null;
            if (!grid)
            {
                EditorUtility.DisplayDialog("YmirLand","Select the imported terrain grid root first.","OK");
                return;
            }
            string path = EditorUtility.OpenFilePanel("Select city.json","","json");
            if (string.IsNullOrEmpty(path)) return;
            try
            {
                if(roads && RoadsFit(path,grid)!=Fit.Whole) return;
                if(!ImportJob.Agreed(roads?"Import the roads?":"Import the buildings?",Stages(Read(path),grid,roads,false,modular))) return;
                var root = Import(path,grid,roads,(GameObject)null,modular);
                if(root!=grid.roadNetwork) Undo.RegisterCreatedObjectUndo(root,"Import city layer");   // the network registers itself
                Selection.activeGameObject = root;
            }
            catch (OperationCanceledException) { }
            catch (Exception e) { EditorUtility.DisplayDialog("YmirLand",e.Message,"OK"); }
        }

        static City Read(string path)
        {
            var city = JsonUtility.FromJson<City>(File.ReadAllText(path));
            if (city == null || city.format!="ymirland.city" || city.version!=1 || city.frame==null ||
                city.buildings==null || city.frame.units!="m" || city.frame.origin!="northwest")
                throw new InvalidDataException("Expected a YmirLand city.json v1 file.");
            return city;
        }

        static double Square(double v) => v*v;

        static double Length(Road[] roads)
        {
            double total=0;
            foreach(var road in roads)
                if(road!=null && road.xyz!=null) for(int i=3;i+2<road.xyz.Length;i+=3)
                    total+=Math.Sqrt(Square(road.xyz[i]-road.xyz[i-3])+Square(road.xyz[i+2]-road.xyz[i-1]));
            return total;
        }

        /// <summary>What is in a city.json, added to what is known of its terrain. Null when it is of another area.</summary>
        internal static WorldSummary Look(string path,WorldSummary terrain)
        {
            var city=Read(path);
            if(string.IsNullOrEmpty(terrain.frameId) || city.frame.frame_id!=terrain.frameId) return null;
            var made=JsonUtility.FromJson<WorldSummary>(JsonUtility.ToJson(terrain));
            Count(made,path,city);
            return made;
        }

        static void Count(WorldSummary s,string path,City city)
        {
            s.city=path;
            var streets=city.roads??new Road[0];
            s.roads=streets.Length; s.roadLength=Length(streets);
            s.surfaceRoads=Array.Exists(streets,r=>r!=null && !r.tunnel && !r.bridge);
            s.buildings=Array.FindAll(city.buildings,b=>b!=null && b.render).Length;
            s.trees=city.vegetation?.instances?.Length??0;
            var box=city.frame.requested_bbox_4326;
            s.placed=box!=null && box.Length==4;
            if(s.placed) { s.latitude=(box[1]+box[3])/2; s.longitude=(box[0]+box[2])/2; }
        }

        static ImportJob.Stage[] Stages(City city,TerrainGrid grid,bool roads,bool trees,bool modular)
        {
            var s=new WorldSummary();
            Count(s,"",city);
            return Stages(s,grid,roads,trees,modular,ArcadeRoads && ArcadeRoadsInstalled);
        }

        /// <summary>What an import of this file does, for the progress bar and the estimate. The usual times are of a
        /// desktop computer.</summary>
        internal static ImportJob.Stage[] Stages(WorldSummary map,TerrainGrid grid,bool roads,bool trees,bool modular,bool arcade)
        {
            var list=new List<ImportJob.Stage>();
            if(roads && arcade) return new[]{new ImportJob.Stage("Road network","network",map.roadLength/1000,.5)};
            if(LevelRoads && !(grid && grid.roadsLevelled) && !ArcadeShapes(grid) && map.roads>0)
                list.Add(new ImportJob.Stage("Ground under the roads","level",map.roadLength/1000,.004));
            if(trees) list.Add(new ImportJob.Stage("Trees","trees",map.trees,.002));
            else if(roads) list.Add(new ImportJob.Stage("Roads","roads",map.roads,.0015));
            else if(modular) list.Add(new ImportJob.Stage("Buildings","modular",map.buildings,.03));
            else list.Add(new ImportJob.Stage("Buildings","buildings",map.buildings,.004));
            if(!trees) list.Add(new ImportJob.Stage("Saving","save",roads?map.roads:map.buildings,.0002));
            return list.ToArray();
        }

        static Material SurfaceMaterial(string path,string output,Material material,string key,Color fallback)
        {
            // FBX material names must never become arbitrary filesystem paths.
            if(!System.Text.RegularExpressions.Regex.IsMatch(key,@"\A[a-z0-9_]{1,64}\z"))
                throw new InvalidDataException("Invalid material key.");
            // Lit window interiors ("window_interior_lit") reuse the textures of their unlit slot.
            // Tinted finishes ("<slot>__rrggbb") and lit window interiors reuse the textures of their plain slot.
            string plain=key.Contains("__")?key.Substring(0,key.IndexOf("__")):key;
            if(plain.EndsWith("_lit")) plain=plain.Substring(0,plain.Length-4);
            var folder=Path.Combine(Path.GetDirectoryName(path),"textures",plain);
            var mat=new Material(material) { name=key,color=fallback };
            unsaved.Add((mat,output+"/"+key+".mat"));
            Texture2D Load(string map)
            {
                var source=Path.Combine(folder,map+".png");
                if(!File.Exists(source)) return null;
                string asset=output+"/"+plain+"_"+map+".png";
                var shared=AssetDatabase.LoadAssetAtPath<Texture2D>(asset);   // another tint of the same finish
                if(shared) return shared;
                File.Copy(source,asset);
                AssetDatabase.ImportAsset(asset,ImportAssetOptions.ForceSynchronousImport);
                var importer=(TextureImporter)AssetImporter.GetAtPath(asset);
                if(map=="normal") importer.textureType=TextureImporterType.NormalMap;
                importer.sRGBTexture=map=="albedo";
                importer.wrapMode=TextureWrapMode.Repeat;
                importer.anisoLevel=8;
                importer.SaveAndReimport();
                return AssetDatabase.LoadAssetAtPath<Texture2D>(asset);
            }
            void Bind(string map,string property,string keyword)
            {
                if(!mat.HasProperty(property)) return;
                var tex=Load(map);
                if(!tex) return;
                mat.SetTexture(property,tex);
                mat.EnableKeyword(keyword);
            }
            var color=Load("albedo");
            if(color)
            {
                mat.mainTexture=color;
                mat.color=Color.white;
                Bind("normal","_BumpMap","_NORMALMAP");
                Bind("ao","_OcclusionMap","_OCCLUSIONMAP");
                Bind("metallic_smoothness","_MetallicGlossMap",
                    mat.HasProperty("_BaseMap")?"_METALLICSPECGLOSSMAP":"_METALLICGLOSSMAP");
                if(mat.HasProperty("_GlossMapScale")) mat.SetFloat("_GlossMapScale",1);
                if(mat.HasProperty("_Smoothness")) mat.SetFloat("_Smoothness",1);
            }
            if(key.Contains("__") && ColorUtility.TryParseHtmlString("#"+key.Substring(key.IndexOf("__")+2),out var tint))
            {
                mat.color=tint;
                if(mat.HasProperty("_BaseColor")) mat.SetColor("_BaseColor",tint);
            }
            if(key=="window_glass") Glaze(mat);
            if(key.EndsWith("_lit")) Glow(mat,Warm);
            return mat;
        }

        // Materials become assets together at the end: each asset created halfway makes Unity look through every mesh
        // made so far, up to half a second for one colour of a large district.
        static readonly List<(Material material,string file)> unsaved=new List<(Material,string)>();

        static void SaveMaterials()
        {
            AssetDatabase.StartAssetEditing();
            try { foreach(var (material,file) in unsaved) AssetDatabase.CreateAsset(material,file); }
            finally { AssetDatabase.StopAssetEditing(); unsaved.Clear(); }
        }

        /// <summary>One tree prefab per leaf class of city.json (broadleaved, needleleaved, palm); others use the fallback.</summary>
        public sealed class TreePalette
        {
            public GameObject fallback, broadleaved, needleleaved, palm;
            public GameObject Pick(string leaf)
            {
                GameObject chosen = leaf=="broadleaved" ? broadleaved : leaf=="needleleaved" ? needleleaved : leaf=="palm" ? palm : null;
                return chosen ? chosen : fallback;
            }
            public bool Any => fallback || broadleaved || needleleaved || palm;
        }

        /// <summary>See-through, glossy glass for the Built-in Standard shader and URP Lit (the kit puts a dark recess
        /// behind every glazed opening, so the glass never shows the wall).</summary>
        public static void Glaze(Material mat)
        {
            var c=mat.color; c.a=.38f; mat.color=c;
            if(mat.HasProperty("_BaseColor")) mat.SetColor("_BaseColor",c);
            if(mat.HasProperty("_Glossiness")) mat.SetFloat("_Glossiness",.94f);
            if(mat.HasProperty("_Smoothness")) mat.SetFloat("_Smoothness",.94f);
            if(mat.HasProperty("_GlossMapScale")) mat.SetFloat("_GlossMapScale",.94f);
            if(mat.HasProperty("_Metallic")) mat.SetFloat("_Metallic",0);
            var src=UnityEngine.Rendering.BlendMode.SrcAlpha;
            if(mat.HasProperty("_Surface"))
            {   // URP Lit, alpha blending.
                mat.SetFloat("_Surface",1); mat.SetFloat("_Blend",0);
                mat.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            }
            else if(mat.HasProperty("_Mode"))
            {   // Built-in Standard "Transparent": premultiplied, so reflections stay at full strength.
                mat.SetFloat("_Mode",3);
                mat.EnableKeyword("_ALPHAPREMULTIPLY_ON");
                mat.DisableKeyword("_ALPHATEST_ON"); mat.DisableKeyword("_ALPHABLEND_ON");
                src=UnityEngine.Rendering.BlendMode.One;
            }
            mat.SetOverrideTag("RenderType","Transparent");
            if(mat.HasProperty("_SrcBlend")) mat.SetFloat("_SrcBlend",(float)src);
            if(mat.HasProperty("_DstBlend")) mat.SetFloat("_DstBlend",(float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            if(mat.HasProperty("_ZWrite")) mat.SetFloat("_ZWrite",0);
            mat.renderQueue=(int)UnityEngine.Rendering.RenderQueue.Transparent;
        }

        static readonly Color Warm=new Color(1f,.6f,.28f)*1.3f;   // a lit room

        /// <summary>Emissive (HDR) colour for the Built-in Standard shader and URP Lit, also baked into lightmaps.</summary>
        public static void Glow(Material mat,Color glow)
        {
            if(!mat.HasProperty("_EmissionColor")) return;
            mat.SetColor("_EmissionColor",glow);
            mat.EnableKeyword("_EMISSION");
            mat.globalIlluminationFlags=MaterialGlobalIlluminationFlags.BakedEmissive;
        }

        const string LitWindowsMenu="Tools/YmirLand/Lit Windows (Night)";

        /// <summary>Share of window bays (0 to 1) whose interior glows warm in modular buildings. 0 turns lit
        /// windows off. The choice per window is stable: the same city.json lights the same windows.</summary>
        public static float LitWindows
        {
            get => SessionState.GetFloat("YmirLand.LitWindows",0);
            set => SessionState.SetFloat("YmirLand.LitWindows",Mathf.Clamp01(value));
        }

        [MenuItem(LitWindowsMenu,false,40)]
        static void ToggleLitWindows() => LitWindows=LitWindows>0?0:.35f;

        [MenuItem(LitWindowsMenu,true)]
        static bool ToggleLitWindowsCheck() { Menu.SetChecked(LitWindowsMenu,LitWindows>0); return true; }

        const string PitchedRoofsMenu="Tools/YmirLand/Pitched Roofs on Untagged Houses";

        /// <summary>Draws a gabled roof on houses whose roof the map does not describe. Off by default: it suits
        /// suburbs and villages, and is wrong where houses have flat roofs.</summary>
        public static bool PitchedRoofs
        {
            get => SessionState.GetBool("YmirLand.PitchedRoofs",false);
            set => SessionState.SetBool("YmirLand.PitchedRoofs",value);
        }

        [MenuItem(PitchedRoofsMenu,false,42)]
        static void TogglePitchedRoofs() => PitchedRoofs=!PitchedRoofs;

        [MenuItem(PitchedRoofsMenu,true)]
        static bool TogglePitchedRoofsCheck() { Menu.SetChecked(PitchedRoofsMenu,PitchedRoofs); return true; }

        static UnityEngine.Object meshes;
        static string meshFile;

        /// <summary>Adds a generated mesh to the import's single Meshes.asset. One file instead of one asset per road,
        /// building and facade batch: a 9,000-building district otherwise spends most of its time refreshing assets.</summary>
        static void Keep(UnityEngine.Object mesh)
        {
            if(!meshes) { meshes=ScriptableObject.CreateInstance<CityMeshes>(); AssetDatabase.CreateAsset(meshes,meshFile); }
            AssetDatabase.AddObjectToAsset(mesh,meshes);
        }

        struct Packed { public Vector3 position; public short nx,ny,nz,nw; public sbyte tx,ty,tz,tw; public Vector2 uv; }

        /// <summary>The same mesh in 32 bytes per vertex instead of 48, with 16-bit indices when they fit.</summary>
        static Mesh Compact(Mesh source)
        {
            var points=source.vertices; var normals=source.normals; var tangents=source.tangents; var uv=source.uv;
            if(normals.Length!=points.Length || tangents.Length!=points.Length || uv.Length!=points.Length) return source;
            short S(float v)=>(short)Mathf.RoundToInt(Mathf.Clamp(v,-1,1)*32767);
            sbyte B(float v)=>(sbyte)Mathf.RoundToInt(Mathf.Clamp(v,-1,1)*127);
            var data=new Packed[points.Length];
            for(int i=0;i<data.Length;i++)
            {
                var n=normals[i]; var t=tangents[i];
                data[i]=new Packed{position=points[i],nx=S(n.x),ny=S(n.y),nz=S(n.z),tx=B(t.x),ty=B(t.y),tz=B(t.z),tw=B(t.w),uv=uv[i]};
            }
            var mesh=new Mesh{name=source.name,indexFormat=data.Length>65535?UnityEngine.Rendering.IndexFormat.UInt32:UnityEngine.Rendering.IndexFormat.UInt16};
            mesh.SetVertexBufferParams(data.Length,
                new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.Position),
                new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.Normal,UnityEngine.Rendering.VertexAttributeFormat.SNorm16,4),
                new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.Tangent,UnityEngine.Rendering.VertexAttributeFormat.SNorm8,4),
                new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.TexCoord0,UnityEngine.Rendering.VertexAttributeFormat.Float32,2));
            mesh.SetVertexBufferData(data,0,0,data.Length);
            mesh.SetTriangles(source.triangles,0);
            mesh.RecalculateBounds();
            UnityEngine.Object.DestroyImmediate(source);
            return mesh;
        }

        /// <summary>Plain walls from the floor of a raised building down into the slope.</summary>
        static void Foundation(GameObject building,Building b,Func<double,double,Vector3> point,float depth,Material material)
        {
            var vertices=new List<Vector3>(); var uv=new List<Vector2>(); var indices=new List<int>();
            foreach(var ring in b.rings)
            {
                var v=ring.xz;
                var a=point(v[v.Length-2],v[v.Length-1]);
                for(int i=0;i<v.Length;i+=2)
                {
                    var c=point(v[i],v[i+1]);
                    float length=Vector3.Distance(a,c);
                    int k=vertices.Count;
                    vertices.AddRange(new[]{a+Vector3.down*depth,c+Vector3.down*depth,c,a});
                    uv.AddRange(new[]{new Vector2(0,-depth)/4f,new Vector2(length,-depth)/4f,new Vector2(length,0)/4f,Vector2.zero});
                    indices.AddRange(new[]{k,k+1,k+2,k,k+2,k+3});
                    a=c;
                }
            }
            var mesh=new Mesh {name="Foundation "+b.id,indexFormat=UnityEngine.Rendering.IndexFormat.UInt32};
            mesh.SetVertices(vertices); mesh.SetUVs(0,uv); mesh.SetTriangles(indices,0);
            mesh.RecalculateNormals(); mesh.RecalculateTangents();
            Keep(mesh);
            var obj=new GameObject("Foundation",typeof(MeshFilter),typeof(MeshRenderer));
            obj.transform.SetParent(building.transform,false);
            obj.GetComponent<MeshFilter>().sharedMesh=mesh;
            obj.GetComponent<MeshRenderer>().sharedMaterial=material;
        }

        /// <summary>Road centre line sampled every 0.75 m or less. Between OSM nodes it follows a centripetal Catmull-Rom
        /// curve, which passes through every node (so junctions stay joined) without loops or overshoot. Turns sharper
        /// than CornerDegrees stay corners: the curve is not carried across them.</summary>
        public const float CornerDegrees=50;

        public static List<Vector3> SmoothRoad(List<Vector3> nodes) => SmoothRoad(nodes,.75f);

        /// <summary>Metres between two samples of a road. Wide terrains have coarse ground and tens of thousands of kilometres
        /// of roads.</summary>
        static float Pitch(float width,float cell) => width>Wide?Mathf.Clamp(cell/4,.75f,3):.75f;

        internal static List<Vector3> SmoothRoad(List<Vector3> nodes,float pitch)
        {
            var points=new List<Vector3>();
            if(nodes.Count==0) return points;
            points.Add(nodes[0]);
            bool Corner(int k)=>k<=0 || k>=nodes.Count-1 ||
                Vector3.Angle(nodes[k]-nodes[k-1],nodes[k+1]-nodes[k])>CornerDegrees;
            for(int i=0;i+1<nodes.Count;i++)
            {
                Vector3 p1=nodes[i],p2=nodes[i+1];
                // At corners, mirror the neighbour so the curve leaves straight along the segment. At a road end, a
                // neighbour extrapolated from the next three nodes keeps the bend going (straight if those turn hard).
                bool Bend(int k)=>k>0 && k<nodes.Count-1 && !Corner(k);
                Vector3 p0=i>0 && !Corner(i)?nodes[i-1]:i==0 && Bend(1) && nodes.Count>2?3*p1-3*p2+nodes[2]:p1+(p1-p2);
                Vector3 p3=i+2<nodes.Count && !Corner(i+1)?nodes[i+2]:i+2==nodes.Count && Bend(i) && i>0?3*p2-3*p1+nodes[i-1]:p2+(p2-p1);
                int steps=Mathf.Max(1,Mathf.CeilToInt(Vector3.Distance(p1,p2)/pitch));
                if(points.Count+steps>100001) break;
                for(int j=1;j<=steps;j++) points.Add(j==steps?p2:CatmullRom(p0,p1,p2,p3,j/(float)steps));
            }
            return points;
        }

        static Vector3 CatmullRom(Vector3 p0,Vector3 p1,Vector3 p2,Vector3 p3,float u)
        {
            float Knot(float t,Vector3 a,Vector3 b)=>t+Mathf.Sqrt(Mathf.Max(Vector3.Distance(a,b),1e-4f));
            float t0=0,t1=Knot(t0,p0,p1),t2=Knot(t1,p1,p2),t3=Knot(t2,p2,p3);
            float t=Mathf.Lerp(t1,t2,u);
            var a1=(t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1;
            var a2=(t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2;
            var a3=(t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3;
            var b1=(t2-t)/(t2-t0)*a1+(t-t0)/(t2-t0)*a2;
            var b2=(t3-t)/(t3-t1)*a2+(t-t1)/(t3-t1)*a3;
            return (t2-t)/(t2-t1)*b1+(t-t1)/(t2-t1)*b2;
        }

        /// <summary>From this length of road on, in metres, samples that add nothing are left out: a whole island at
        /// 0.75 m would take tens of millions of vertices.</summary>
        const float ManyRoads=150000;

        /// <summary>From this number of roads on they are joined by tile and pavement, without splines. One object with a
        /// spline and a mesh for each of the half a million roads of a country takes more memory than a computer has.</summary>
        internal static int Joined=50000;

        /// <summary>The roads of one tile with the same pavement, until they fill a mesh with 16-bit indices.</summary>
        sealed class Strips
        {
            public readonly List<Vector3> vertices=new List<Vector3>();
            public readonly List<Vector2> uv=new List<Vector2>();
            public readonly List<int> triangles=new List<int>();
            public Vector3 corner; public Material pavement; public string name; public int made;

            public bool Fits(int more) => vertices.Count+more<=65535;

            public void Add(List<Vector3> v,List<Vector2> u,List<int> t)
            {
                int first=vertices.Count;
                vertices.AddRange(v); uv.AddRange(u);
                foreach(int i in t) triangles.Add(first+i);
            }

            public void Clear() { vertices.Clear(); uv.Clear(); triangles.Clear(); }
        }

        /// <summary>Metres across from which roads count from the corner of their tile instead of the corner of the grid.</summary>
        internal const float Wide=60000;

        /// <summary>The points of a smooth road without those on a straight and even stretch: what is left stays within
        /// two centimetres of the full line, over the ground too, and no gap is longer than twelve metres.</summary>
        static List<Vector3> Thin(List<Vector3> points,Func<Vector3,float> ground)
        {
            const float close=.02f, longest=12;
            var heights=points.ConvertAll(p=>ground(p));
            var kept=new List<Vector3>{points[0]};
            for(int a=0;a<points.Count-1;)
            {
                int b=a+1;
                while(b+1<points.Count)
                {
                    Vector3 from=points[a], along=points[b+1]-from;
                    float length=along.magnitude;
                    if(length>longest || length<1e-4f) break;
                    bool even=true;
                    for(int k=a+1;k<=b && even;k++)
                    {
                        var p=points[k]-from;
                        float t=Vector3.Dot(p,along)/(length*length);
                        even=(p-along*t).sqrMagnitude<=close*close
                            && Mathf.Abs(heights[k]-Mathf.Lerp(heights[a],heights[b+1],t))<=close;
                    }
                    if(!even) break;
                    b++;
                }
                kept.Add(points[b]);
                a=b;
            }
            return kept;
        }

        public static GameObject Import(string path, TerrainGrid grid, bool roads=false, GameObject tree=null,bool modular=false)
            => Import(path,grid,roads,tree?new TreePalette{fallback=tree}:null,modular);

        public static GameObject Import(string path, TerrainGrid grid, bool roads, TreePalette palette, bool modular=false)
        {
            bool tree=palette!=null && palette.Any;
            var city=Read(path);
            using(var job=new ImportJob(tree?"trees":roads?"roads":"buildings",Stages(city,grid,roads,tree,modular)))
            {
                var made=Import(path,city,grid,roads,tree,palette,modular);
                if(made) job.Finish();
                return made;
            }
        }

        static GameObject Import(string path,City city,TerrainGrid grid,bool roads,bool tree,TreePalette palette,bool modular)
        {
            var frame=city.frame;
            if (!grid || !grid.At(0,0) || string.IsNullOrEmpty(grid.frameId) || frame.frame_id!=grid.frameId)
                throw new InvalidDataException("Select the terrain exported from the same geographic area.");
            float side=grid.At(0,0).terrainData.size.x;
            float width=side*grid.columns, depth=side*grid.rows;
            // A wide terrain is rounded to steps that a float holds, up to a metre for a million.
            if (!(frame.width_m>0 && frame.depth_m>0 && Math.Abs(Math.Max(frame.width_m,frame.depth_m)-width)<Math.Max(.1,width*2e-6)
                && Mathf.Abs(width-depth)<.1f))
                throw new InvalidDataException("Use the full geographic terrain without cropping.");
            if (roads && (city.roads==null || !Array.Exists(city.roads,r=>r!=null && !r.tunnel && !r.bridge)))
                throw new InvalidDataException("No surface roads in this area.");
            if (!tree && !roads && !Array.Exists(city.buildings,b=>b!=null && b.render))
                throw new InvalidDataException("No building footprints in this area.");

            Vector3 Point(double x,double south) => From(x,south,Vector3.zero);
            // Metres from a corner of a tile: hundreds of kilometres from the origin, a float has steps of centimetres.
            Vector3 From(double x,double south,Vector3 corner)
            {
                if (!(x>=-.002 && x<=frame.width_m+.002 && south>=-.002 && south<=frame.depth_m+.002))
                    throw new InvalidDataException("Building coordinates outside terrain.");
                return new Vector3((float)(Math.Min(1,Math.Max(0,x/frame.width_m))*width-corner.x),0,
                    (float)((1-Math.Min(1,Math.Max(0,south/frame.depth_m)))*depth-corner.z));
            }
            float Ground(Vector3 p)
            {
                int x=Mathf.Min((int)(p.x/side),grid.columns-1);
                int z=Mathf.Min((int)(p.z/side),grid.rows-1);
                var tile=grid.At(x,grid.rows-1-z);
                return tile.transform.localPosition.y+tile.terrainData.GetInterpolatedHeight(p.x/side-x,p.z/side-z);
            }
            float GroundFrom(Vector3 p,int column,int up)
            {
                float u=p.x/side, v=p.z/side;
                int x=Mathf.Clamp(Mathf.FloorToInt(u)+column,0,grid.columns-1), z=Mathf.Clamp(Mathf.FloorToInt(v)+up,0,grid.rows-1);
                var tile=grid.At(x,grid.rows-1-z);
                return tile.transform.localPosition.y+tile.terrainData.GetInterpolatedHeight(u-(x-column),v-(z-up));
            }
            if(roads && ArcadeRoads && ArcadeRoadsInstalled) return ArcadeNetwork(path,city,grid,width,depth);
            Level(city,grid,(x,south)=>Point(x,south),side);
            var plants=city.vegetation?.instances;
            if(tree && (plants==null || plants.Length==0))
            {   // Above the tree line, in deserts or in dense centres the map has no tree points.
                Debug.LogWarning("YmirLand: this map has no tree points, so no trees were planted.");
                return null;
            }
            if(tree)
            {
                foreach(var model in new[]{palette.fallback,palette.broadleaved,palette.needleleaved,palette.palm})
                    if(model && !PrefabUtility.IsPartOfPrefabAsset(model))
                        throw new InvalidDataException("Tree models must be prefab or model assets.");
                var group=new GameObject("YmirLand Vegetation");
                group.transform.SetParent(grid.transform,false);
                try
                {
                    int skipped=0, planted=0;
                    foreach(var plant in plants)
                    {
                        ImportJob.Tell("trees",(double)planted++/plants.Length);
                        if(!(plant.height>0 && plant.height<=200))
                            throw new InvalidDataException("Invalid tree height.");
                        var model=palette.Pick(plant.leaf);
                        if(!model) { skipped++; continue; }
                        var p=Point(plant.x,plant.z);
                        p.y=Ground(p);
                        var instance=(GameObject)PrefabUtility.InstantiatePrefab(model,group.transform);
                        instance.name=plant.id+" "+plant.species+(string.IsNullOrEmpty(plant.leaf)?"":" "+plant.leaf);
                        var t=instance.transform;
                        t.localPosition=p;
                        uint seed=17;
                        foreach(char c in plant.id) seed=unchecked(seed*31+c);
                        t.localRotation=Quaternion.Euler(0,seed%360,0)*t.localRotation;
                        // The first LOD is the tree. An impostor card carries wider bounds, so that it is never culled early.
                        var levels=instance.GetComponentInChildren<LODGroup>();
                        var renderers=levels && levels.lodCount>0
                            ?Array.FindAll(levels.GetLODs()[0].renderers,r=>r is MeshRenderer)
                            :instance.GetComponentsInChildren<MeshRenderer>();
                        if(renderers.Length==0) throw new InvalidDataException("Tree requires a mesh renderer.");
                        Bounds bounds=renderers[0].bounds;
                        foreach(var r in renderers) bounds.Encapsulate(r.bounds);
                        if(bounds.size.y<.001f) throw new InvalidDataException("Empty tree mesh.");
                        float factor=plant.height/bounds.size.y;
                        float bottom=bounds.min.y-t.position.y;
                        t.localScale*=factor;
                        t.localPosition=p-Vector3.up*(bottom*factor);
                    }
                    if(skipped==plants.Length) throw new InvalidDataException("No tree model matches these leaf classes. Set the fallback model.");
                    if(skipped>0) Debug.Log($"YmirLand: {skipped} trees without a model for their leaf class were skipped.");
                    UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(group.scene);
                    return group;
                }
                catch
                {
                    UnityEngine.Object.DestroyImmediate(group);
                    throw;
                }
            }
            var output=Places.NewFolder(roads?"Roads":"City");
            var root=new GameObject(roads?"YmirLand Roads":"YmirLand City");
            root.transform.SetParent(grid.transform,false);
            // An active spline container listens to the changes of every spline, so thousands of roads would each be told
            // about every point of the others. They wake up together at the end.
            root.SetActive(false);
            meshes=null; unsaved.Clear();
            meshFile=output+"/Meshes.asset";
            Facades kit=null;
            try
            {
                var pipeline=UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline;
                var material=pipeline ? pipeline.defaultMaterial : AssetDatabase.GetBuiltinExtraResource<Material>("Default-Material.mat");
                kit=modular ? new Facades(output,material,path,new Neighbours(city.buildings,Point,Ground)) : null;
                int serial=0, built=0;
                if (roads)
                {
                    var library=new Dictionary<string,Material>();
                    Material Pavement(string surface,string kind)
                    {
                        // Without a surface tag, only the class tells a trail from a street.
                        if(string.IsNullOrEmpty(surface) && (kind=="path" || kind=="track" || kind=="bridleway" || kind=="via_ferrata"))
                            surface="ground";
                        // Pavements and stairs beside the street are concrete unless the map says otherwise.
                        if((kind=="footway" || kind=="pedestrian" || kind=="steps") && (string.IsNullOrEmpty(surface) || surface=="paved"))
                            surface="concrete";
                        string key;
                        switch (surface)
                        {
                            case "gravel": case "fine_gravel": case "compacted": case "pebblestone":
                            case "rock": case "stone": case "ice": case "snow": key="road_gravel"; break;
                            case "dirt": case "ground": case "earth": case "unpaved": case "mud": case "sand":
                            case "grass": case "woodchips": key="road_rural_dirt"; break;
                            case "sett": case "cobblestone": case "unhewn_cobblestone": key="road_cobblestone"; break;
                            case "concrete" when kind=="footway" || kind=="pedestrian" || kind=="steps":
                            case "paving_stones" when kind=="footway" || kind=="pedestrian" || kind=="steps": key="trim_concrete"; break;
                            default: key="road_asphalt_new"; break;
                        }
                        if(library.TryGetValue(key,out var cached)) return cached;
                        var mat=SurfaceMaterial(path,output,material,key,key=="trim_concrete"?new Color(.62f,.61f,.58f):new Color(.19f,.21f,.24f));
                        if(key=="trim_concrete")
                        {   // The facade trim is near white; worn pavement is darker.
                            var worn=mat.mainTexture?new Color(.72f,.71f,.69f):mat.color;
                            mat.color=worn;
                            if(mat.HasProperty("_BaseColor")) mat.SetColor("_BaseColor",worn);
                            EditorUtility.SetDirty(mat);
                        }
                        library.Add(key,mat);
                        return mat;
                    }
                    bool many=Length(city.roads)>ManyRoads;
                    bool joined=city.roads.Length>=Joined;
                    var batches=new Dictionary<(int,int,Material),Strips>();
                    void Lay(string name,Vector3 corner,List<Vector3> vertices,List<Vector2> uv,List<int> triangles,Material pavement,Spline spline)
                    {
                        var obj=new GameObject(name,typeof(MeshFilter),typeof(MeshRenderer));
                        obj.transform.SetParent(root.transform,false);
                        obj.transform.localPosition=corner;
                        if(spline!=null) obj.AddComponent<SplineContainer>().Spline=spline;
                        var mesh=new Mesh {name=name,indexFormat=joined && vertices.Count<=65535?UnityEngine.Rendering.IndexFormat.UInt16:UnityEngine.Rendering.IndexFormat.UInt32};
                        mesh.SetVertices(vertices);
                        mesh.SetUVs(0,uv);
                        mesh.SetTriangles(triangles,0);
                        mesh.RecalculateNormals();
                        mesh.RecalculateTangents();
                        if(joined) mesh=Compact(mesh);
                        serial++; Keep(mesh);
                        obj.GetComponent<MeshFilter>().sharedMesh=mesh;
                        obj.GetComponent<MeshRenderer>().sharedMaterial=pavement;
                    }
                    void Close(Strips s)
                    {
                        if(s.vertices.Count==0) return;
                        Lay(s.name+" "+s.made++,s.corner,s.vertices,s.uv,s.triangles,s.pavement,null);
                        s.Clear();
                    }
                    int samples=grid.Samples;
                    int done=0;
                    // Between two samples of the terrain the ground is flat: narrower strips would add nothing.
                    float strip=many?Mathf.Max(.75f,side/(samples-1)/2):.75f;
                    foreach (var road in city.roads)
                    {
                        ImportJob.Tell("roads",(double)done++/city.roads.Length);
                        if (road==null || road.bridge || road.tunnel) continue;
                        if (road.xyz==null || road.xyz.Length<6 || road.xyz.Length%3!=0 || !(road.width>0 && road.width<=200))
                            throw new InvalidDataException("Invalid road geometry.");
                        // Separate overlapping pavement layers at mixed-surface intersections.
                        var pavement=Pavement(road.surface,road.@class);
                        float lift=.2f+(pavement.name=="road_asphalt_new"?.09f:
                            pavement.name=="road_cobblestone"?.06f:pavement.name=="road_gravel"?.03f:0f);
                        // On a wide terrain each road counts from the corner of its tile.
                        var first=Point(road.xyz[0],road.xyz[2]);
                        int column=width>Wide?Mathf.Min((int)(first.x/side),grid.columns-1):0, up=width>Wide?Mathf.Min((int)(first.z/side),grid.rows-1):0;
                        var corner=new Vector3(column*side,0,up*side);
                        float Below(Vector3 p) => GroundFrom(p,column,up);
                        var nodes=new List<Vector3>();
                        for(int i=0;i<road.xyz.Length;i+=3)
                        {
                            var node=From(road.xyz[i],road.xyz[i+2],corner);
                            if(nodes.Count==0 || Vector3.Distance(nodes[nodes.Count-1],node)>=.001f) nodes.Add(node);
                        }
                        var points=SmoothRoad(nodes,Pitch(width,side/(samples-1)));
                        if(points.Count>100000) throw new InvalidDataException("Road exceeds sample budget.");
                        if(points.Count<2) continue;
                        if(many) points=Thin(points,Below);
                        var spline=joined?null:new Spline();
                        var vertices=new List<Vector3>();
                        var triangles=new List<int>();
                        var uv=new List<Vector2>();
                        float distance=0;
                        int strips=Mathf.CeilToInt(road.width/strip);
                        for(int i=0;i<points.Count;i++)
                        {
                            var p=points[i];
                            if(i>0) distance+=Vector3.Distance(points[i-1],p);
                            var prev=i>0?(p-points[i-1]).normalized:(points[1]-p).normalized;
                            var next=i+1<points.Count?(points[i+1]-p).normalized:prev;
                            var direction=(prev+next).normalized;
                            if(direction.sqrMagnitude<.5f) direction=next;
                            var lateral=Vector3.Cross(Vector3.up,direction)/Mathf.Max(.5f,Vector3.Dot(direction,next));
                            spline?.Add(new BezierKnot(p+Vector3.up*(Below(p)+lift)),TangentMode.Linear);
                            for(int j=0;j<=strips;j++)
                            {
                                var q=p+lateral*(road.width*(j/(float)strips-.5f));
                                q.x=Mathf.Clamp(q.x,-corner.x,width-corner.x);
                                q.z=Mathf.Clamp(q.z,-corner.z,depth-corner.z);
                                q.y=Below(q)+lift;
                                int k=vertices.Count;
                                vertices.Add(q);
                                uv.Add(new Vector2(road.width*j/strips,distance)/4f);
                                if(i>0 && j>0)
                                {
                                    int a=k-strips-2;
                                    triangles.AddRange(new[]{a,k-1,k,a,k,a+1});
                                }
                            }
                        }
                        if(!joined)
                        {
                            Lay(road.id+" #"+road.segment,corner,vertices,uv,triangles,pavement,spline);
                            continue;
                        }
                        // The tile where the road starts, also on a grid whose roads all count from its corner.
                        int east=Mathf.Clamp((int)(first.x/side),0,grid.columns-1), north=Mathf.Clamp((int)(first.z/side),0,grid.rows-1);
                        if(!batches.TryGetValue((east,north,pavement),out var batch))
                            batches[(east,north,pavement)]=batch=new Strips{corner=corner,pavement=pavement,name=$"{pavement.name} {east}_{grid.rows-1-north}"};
                        if(!batch.Fits(vertices.Count)) Close(batch);
                        batch.Add(vertices,uv,triangles);
                    }
                    foreach(var batch in batches.Values) Close(batch);
                    if(joined) Debug.Log($"YmirLand: {city.roads.Length} roads were joined by tile and pavement, without splines.");
                }
                else foreach (var b in city.buildings)
                {
                    ImportJob.Tell(modular?"modular":"buildings",(double)built++/city.buildings.Length);
                    if (b==null || !b.render) continue;
                    if (b.rings==null || b.rings.Length==0 || b.roof_xz==null || b.roof_xz.Length<6 ||
                        b.roof_xz.Length%6!=0 || !(b.min_height>=0 && b.height>b.min_height && b.height<=10000))
                        throw new InvalidDataException("Invalid building footprint or height.");
                    var vertices=new List<Vector3>();
                    var indices=new List<int>();
                    var bays=new List<float>();   // position along the wall, in facade modules
                    if(kit!=null && PitchedRoofs) Facades.Pitch(b,Point);
                    float rise=kit==null?0:Facades.Rise(b,Point);
                    b.height-=rise;
                    float ground=float.PositiveInfinity, low=ground, high=float.NegativeInfinity;
                    void Sample(Vector3 p) { float y=Ground(p); low=Mathf.Min(low,y); high=Mathf.Max(high,y); }
                    foreach (var ring in b.rings)
                    {
                        var coords=ring.xz;
                        if (coords==null || coords.Length<6 || coords.Length%2!=0)
                            throw new InvalidDataException("Invalid building ring.");
                        var a=Point(coords[coords.Length-2],coords[coords.Length-1]);
                        for (int i=0;i<coords.Length;i+=2)
                        {
                            var c=Point(coords[i],coords[i+1]);
                            ground=Mathf.Min(ground,Ground(c));
                            int samples=Mathf.Clamp(Mathf.CeilToInt(Vector3.Distance(a,c)/2),1,500);
                            for(int s=1;s<=samples;s++) Sample(Vector3.Lerp(a,c,s/(float)samples));
                            int k=vertices.Count;
                            vertices.Add(a+Vector3.up*b.min_height);
                            vertices.Add(c+Vector3.up*b.min_height);
                            vertices.Add(c+Vector3.up*b.height);
                            vertices.Add(a+Vector3.up*b.height);
                            indices.AddRange(new[]{k,k+1,k+2,k,k+2,k+3});
                            float span=Vector3.Distance(a,c), count=span<.5f?0:Mathf.Max(1,Mathf.RoundToInt(span/3));
                            int turn=bays.Count/4*3;   // each wall starts at other windows of the texture
                            bays.AddRange(new float[]{turn+count,turn,turn,turn+count});   // modules run from this corner back to the last
                            a=c;
                        }
                    }
                    int wallIndices=indices.Count;
                    for (int i=0;i<b.roof_xz.Length;i+=6)
                    {
                        int k=vertices.Count;
                        for (int j=i;j<i+6;j+=2)
                            vertices.Add(Point(b.roof_xz[j],b.roof_xz[j+1])+Vector3.up*b.height);
                        bool up=Vector3.Cross(vertices[k+1]-vertices[k],vertices[k+2]-vertices[k]).y>0;
                        indices.AddRange(new[]{k,up?k+1:k+2,up?k+2:k+1});
                        Sample((vertices[k]+vertices[k+1]+vertices[k+2])/3);
                    }
                    // On a steep site a building set on its lowest corner disappears into the slope. Raise it until one
                    // storey clears the highest ground, and close the gap below with a foundation.
                    float floorY=b.min_height>0?ground:Mathf.Max(ground,high+Mathf.Min(3,b.height)-b.height);
                    if(kit!=null && floorY>ground)
                    {   // The downhill side gets up to three real storeys; the foundation only covers what is left.
                        int floors=Facades.Floors(b);
                        float storey=b.height/floors;
                        b.basement=Mathf.Min(3,Mathf.FloorToInt((floorY-ground)/storey));
                        if(b.basement>0)
                        {
                            float extra=b.basement*storey;
                            for(int i=0;i<vertices.Count;i++) if(vertices[i].y>0) vertices[i]+=Vector3.up*extra;
                            b.height+=extra; b.levels=floors+b.basement; floorY-=extra;
                        }
                    }
                    var mesh=new Mesh {name=b.id};
                    if (vertices.Count>65535) mesh.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
                    mesh.SetVertices(vertices);
                    bool gravel=kit!=null && rise==0;
                    if(kit!=null)
                    {   // Walls count bays and storeys for the distant windows; the roof repeats every four metres.
                        var start=Facades.Offset(b);
                        float storey=(b.height-b.min_height)/Facades.Floors(b);
                        var uv=new List<Vector2>();
                        for(int i=0;i<vertices.Count;i++)
                            uv.Add(i<bays.Count?(start+new Vector2(bays[i],(vertices[i].y-b.min_height)/storey))/Cells:
                                new Vector2(vertices[i].x,vertices[i].z)/4f);
                        mesh.SetUVs(0,uv);
                    }
                    if(gravel)
                    {
                        mesh.subMeshCount=2;
                        mesh.SetTriangles(indices,0,wallIndices,0);
                        mesh.SetTriangles(indices,wallIndices,indices.Count-wallIndices,1);
                    }
                    else mesh.SetTriangles(indices,0);
                    mesh.RecalculateNormals();
                    if(gravel) mesh.RecalculateTangents();
                    serial++; Keep(mesh);
                    var obj=new GameObject(b.id,typeof(MeshFilter),typeof(MeshRenderer));
                    obj.transform.SetParent(root.transform,false);
                    obj.transform.localPosition=Vector3.up*floorY;
                    obj.GetComponent<MeshFilter>().sharedMesh=mesh;
                    obj.GetComponent<MeshRenderer>().sharedMaterials=gravel?
                        new[]{kit.Distant(b,Point),kit.Finish(Facades.Remap("roof_flat_gravel",b))}:new[]{kit!=null?kit.Distant(b,Point):material};
                    kit?.Build(obj,b,Point,serial,rise,p=>Ground(p)-floorY,floorY);
                    if(floorY-ground>.05f)
                        Foundation(obj,b,Point,floorY-low+.3f,kit!=null?kit.Finish("facade_concrete"):material);
                    if(kit!=null) Levels(obj);
                }
                if (roads) foreach(var tile in grid.tiles)
                {
                    Undo.RecordObject(tile,"Road terrain precision");
                    tile.heightmapPixelError=Mathf.Min(1,tile.heightmapPixelError);
                    EditorUtility.SetDirty(tile);
                }
                root.SetActive(true);
                if(!roads) AddColliders(root,Colliders);
                ImportJob.Tell("save",0);
                SaveMaterials(); kit?.Report();
                AssetDatabase.SaveAssets();   // writes Meshes.asset once
                File.Copy(path,output+"/city.json");
                AssetDatabase.ImportAsset(output+"/city.json");
                UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(root.scene);
                return root;
            }
            catch
            {
                UnityEngine.Object.DestroyImmediate(root);
                AssetDatabase.DeleteAsset(output);
                throw;
            }
            finally { kit?.Dispose(); }
        }
    }
}
