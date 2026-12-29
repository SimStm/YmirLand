using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    public static partial class CityImporter
    {
        const string FullFacadesMenu="Tools/YmirLand/Full Facade Detail";

        /// <summary>Window frames and sills on every storey. Off by default: a dense district has several hundred
        /// thousand windows, so frames stay on the storeys near the street and out of narrow gaps.</summary>
        public static bool FullFacades
        {
            get => SessionState.GetBool("YmirLand.FullFacades",false);
            set => SessionState.SetBool("YmirLand.FullFacades",value);
        }

        [MenuItem(FullFacadesMenu,false,44)]
        static void ToggleFullFacades() => FullFacades=!FullFacades;

        [MenuItem(FullFacadesMenu,true)]
        static bool ToggleFullFacadesCheck() { Menu.SetChecked(FullFacadesMenu,FullFacades); return true; }

        const int DetailFloors=3;   // storeys above the street with window frames
        const float Gap=3;          // metres to a neighbour below which nobody sees a frame

        /// <summary>Footprints and lowest possible roof of each building, to find walls that touch a neighbour.</summary>
        sealed class Neighbours
        {
            const float Cell=16;
            readonly List<(Building owner,List<Vector2[]> rings,float top)> all=new List<(Building,List<Vector2[]>,float)>();
            readonly Dictionary<(int,int),List<int>> cells=new Dictionary<(int,int),List<int>>();

            public Neighbours(IEnumerable<Building> buildings,Func<double,double,Vector3> point,Func<Vector3,float> ground)
            {
                foreach(var b in buildings)
                {
                    if(b==null || !b.render || b.min_height>0 || b.rings==null) continue;
                    var rings=new List<Vector2[]>();
                    float low=float.PositiveInfinity;
                    Vector2 min=Vector2.positiveInfinity, max=Vector2.negativeInfinity;
                    foreach(var ring in b.rings)
                    {
                        if(ring.xz==null || ring.xz.Length<6 || ring.xz.Length%2!=0) continue;
                        var line=new Vector2[ring.xz.Length/2];
                        for(int i=0;i<line.Length;i++)
                        {
                            var p=point(ring.xz[2*i],ring.xz[2*i+1]);
                            low=Mathf.Min(low,ground(p));
                            line[i]=new Vector2(p.x,p.z);
                            min=Vector2.Min(min,line[i]); max=Vector2.Max(max,line[i]);
                        }
                        rings.Add(line);
                    }
                    if(rings.Count==0) continue;
                    // A pitched roof is lower at the eaves; the building may stand higher than this on a slope, never lower.
                    bool pitched=PitchedRoofs || !string.IsNullOrEmpty(b.roof_shape) && b.roof_shape!="flat";
                    all.Add((b,rings,low+b.height*(pitched?.6f:1)));
                    for(int z=(int)(min.y/Cell);z<=(int)(max.y/Cell);z++) for(int x=(int)(min.x/Cell);x<=(int)(max.x/Cell);x++)
                    {
                        if(!cells.TryGetValue((x,z),out var list)) cells[(x,z)]=list=new List<int>();
                        list.Add(all.Count-1);
                    }
                }
            }

            /// <summary>Height of the tallest other building standing at this place, or minus infinity.</summary>
            public float Top(Building self,Vector3 p)
            {
                float top=float.NegativeInfinity;
                if(!cells.TryGetValue(((int)(p.x/Cell),(int)(p.z/Cell)),out var list)) return top;
                foreach(int k in list)
                {
                    var (owner,rings,height)=all[k];
                    if(owner==self || height<=top) continue;
                    bool inside=false;   // even-odd over every ring: a courtyard is outside
                    foreach(var line in rings)
                        for(int i=0,j=line.Length-1;i<line.Length;j=i++)
                            if(line[i].y>p.z!=line[j].y>p.z && p.x<(line[j].x-line[i].x)*(p.z-line[i].y)/(line[j].y-line[i].y)+line[i].x) inside=!inside;
                    if(inside) top=height;
                }
                return top;
            }
        }

        /// <summary>A facade module without the faces nobody can see. Modules are made of closed boxes whose street side
        /// is -Z: faces towards the building, sides at or behind the wall plane and edges of thin sheets go.</summary>
        static Mesh Slim(Mesh source)
        {
            var points=source.vertices; var normals=source.normals; var tangents=source.tangents; var uv=source.uv;
            var keptPoints=new List<Vector3>(); var keptNormals=new List<Vector3>(); var keptTangents=new List<Vector4>(); var keptUv=new List<Vector2>();
            var parts=new List<List<int>>();
            for(int s=0;s<source.subMeshCount;s++)
            {
                var part=new List<int>(); parts.Add(part);
                var index=new Dictionary<int,int>();
                var triangles=source.GetTriangles(s);
                for(int i=0;i<triangles.Length;i+=3)
                {
                    Vector3 a=points[triangles[i]], b=points[triangles[i+1]], c=points[triangles[i+2]];
                    float facing=Vector3.Cross(b-a,c-a).normalized.z;
                    float front=Mathf.Min(a.z,b.z,c.z), back=Mathf.Max(a.z,b.z,c.z);
                    if(facing>.5f || facing>-.5f && (front>-.002f || back-front<.02f)) continue;
                    for(int k=i;k<i+3;k++)
                    {
                        int v=triangles[k];
                        if(!index.TryGetValue(v,out int at))
                        {
                            index[v]=at=keptPoints.Count;
                            keptPoints.Add(points[v]);
                            if(normals.Length>0) keptNormals.Add(normals[v]);
                            if(tangents.Length>0) keptTangents.Add(tangents[v]);
                            if(uv.Length>0) keptUv.Add(uv[v]);
                        }
                        part.Add(at);
                    }
                }
            }
            var mesh=new Mesh{name=source.name,hideFlags=HideFlags.HideAndDontSave};
            mesh.SetVertices(keptPoints);
            if(normals.Length>0) mesh.SetNormals(keptNormals);
            if(tangents.Length>0) mesh.SetTangents(keptTangents);
            if(uv.Length>0) mesh.SetUVs(0,keptUv);
            mesh.subMeshCount=parts.Count;
            for(int s=0;s<parts.Count;s++) mesh.SetTriangles(parts[s],s);
            return mesh;
        }
    }
}
