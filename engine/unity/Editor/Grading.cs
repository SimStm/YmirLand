using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    public static partial class CityImporter
    {
        const string LevelRoadsMenu="Tools/YmirLand/Level Terrain Under Roads";

        /// <summary>Reshapes the terrain under streets before the first city layer of a grid is imported: flat across
        /// the road, smooth along it, with a bank on each side. Trails, footways and steps keep the measured relief.</summary>
        public static bool LevelRoads
        {
            get => SessionState.GetBool("YmirLand.LevelRoads",true);
            set => SessionState.SetBool("YmirLand.LevelRoads",value);
        }

        [MenuItem(LevelRoadsMenu,false,41)]
        static void ToggleLevelRoads() => LevelRoads=!LevelRoads;

        [MenuItem(LevelRoadsMenu,true)]
        static bool ToggleLevelRoadsCheck() { Menu.SetChecked(LevelRoadsMenu,LevelRoads); return true; }

        // Through roads first; from Local on, streets that yield to them.
        static readonly string[] Streets={"motorway","trunk","primary","secondary","tertiary",
            "motorway_link","trunk_link","primary_link","secondary_link","tertiary_link",
            "unclassified","residential","busway","road","living_street","service"};
        static readonly int Local=Array.IndexOf(Streets,"unclassified");

        /// <summary>Levels once per grid, whichever layer comes first, so buildings, roads and trees share one ground.
        /// An Arcade Road Builder network shapes the ground itself.</summary>
        static void Level(City city,TerrainGrid grid,Func<float,float,Vector3> point,float side)
        {
            if(!LevelRoads || grid.roadsLevelled || grid.roadNetwork || city.roads==null) return;
            var streets=Array.FindAll(city.roads,r=>r!=null && !r.bridge && !r.tunnel && r.@class!=null && Array.IndexOf(Streets,r.@class)>=0
                && r.xyz!=null && r.xyz.Length>=6 && r.xyz.Length%3==0 && r.width>0 && r.width<=200);
            if(streets.Length==0) return;
            foreach(var layer in new[]{"YmirLand City","YmirLand Roads","YmirLand Vegetation"})
                if(grid.transform.Find(layer))
                {
                    Debug.LogWarning("YmirLand: this terrain already has city layers, so the ground under the roads was not levelled. Import the terrain again to level it.");
                    return;
                }
            int n=grid.At(0,0).terrainData.heightmapResolution, quads=n-1;
            foreach(var tile in grid.tiles) if(tile.terrainData.heightmapResolution!=n) return;
            int w=grid.columns*quads+1, h=grid.rows*quads+1;
            float cell=side/quads;
            var before=new float[w*h];   // metres, south to north
            for(int z=0;z<grid.rows;z++) for(int x=0;x<grid.columns;x++)
            {
                var tile=grid.At(x,grid.rows-1-z);
                var values=tile.terrainData.GetHeights(0,0,n,n);
                float scale=tile.terrainData.size.y, y0=tile.transform.localPosition.y;
                for(int j=0;j<n;j++) for(int i=0;i<n;i++) before[(z*quads+j)*w+x*quads+i]=y0+values[j,i]*scale;
            }
            var lanes=new List<Lane>();
            foreach(var road in streets)
            {
                var nodes=new List<Vector3>();
                for(int i=0;i<road.xyz.Length;i+=3)
                {
                    var node=point(road.xyz[i],road.xyz[i+2]);
                    if(nodes.Count==0 || Vector3.Distance(nodes[nodes.Count-1],node)>=.001f) nodes.Add(node);
                }
                var line=SmoothRoad(nodes);
                if(line.Count<2 || line.Count>100000) continue;
                // The flat part reaches one cell diagonal past the pavement: every height the pavement touches is level.
                var lane=new Lane{line=line,flat=road.width/2+.3f+1.42f*cell,pull=Array.IndexOf(Streets,road.@class)<Local?3:1};
                lane.Reach(cell,w,h);
                lanes.Add(lane);
            }

            // Streets negotiate one surface: each smooths its own profile, the surface takes the average weighted by
            // the distance to each centre line, and the profiles are read again from it. Where streets meet they end up
            // sharing one continuous shape, with no ruling street and no lip where the pavements overlap.
            var after=(float[])before.Clone();
            var weight=new float[w*h]; var sum=new float[w*h]; var bank=new float[w*h];
            for(int round=0;round<10;round++)
            {
                Array.Clear(weight,0,weight.Length); Array.Clear(sum,0,sum.Length);
                var ground=round==0?before:after;
                float Height(Vector3 p)
                {
                    float u=Mathf.Clamp(p.x/cell,0,w-1.001f), v=Mathf.Clamp(p.z/cell,0,h-1.001f);
                    int i=(int)u, j=(int)v; u-=i; v-=j; int k=j*w+i;
                    return Mathf.Lerp(Mathf.Lerp(ground[k],ground[k+1],u),Mathf.Lerp(ground[k+w],ground[k+w+1],u),v);
                }
                foreach(var lane in lanes)
                {
                    lane.profile=Profile(lane.line,Height,10);
                    if(round==0) lane.first=lane.profile;   // a pull to it limits how deep repeated smoothing cuts
                    else for(int i=0;i<lane.first.Length;i++) lane.profile[i]=Mathf.Lerp(lane.profile[i],lane.first[i],.1f);
                    float reach=lane.flat+lane.bank, first=lane.Slope(0), last=lane.Slope(lane.line.Count-1);
                    foreach(var c in lane.cells)
                    {
                        float height=Mathf.Lerp(lane.profile[c.segment],lane.profile[c.segment+1],c.t)+c.over*(c.over<0?first:last);
                        float g=1-c.distance/reach; g=g*g*g*lane.pull;
                        weight[c.index]+=g; sum[c.index]+=g*height;
                        if(round==0) bank[c.index]=Mathf.Max(bank[c.index],1-Mathf.InverseLerp(lane.flat,reach,c.distance));
                    }
                }
                for(int k=0;k<after.Length;k++)
                    if(weight[k]>1e-9f) after[k]=Mathf.Lerp(before[k],sum[k]/weight[k],Mathf.SmoothStep(0,1,bank[k]));
            }
            for(int k=0;k<before.Length;k++)
            {
                float f=1;
                if(grid.worldMode)   // neighbouring world cells must keep identical borders
                    f=Mathf.SmoothStep(0,1,Mathf.Min(Mathf.Min(k%w,w-1-k%w),Mathf.Min(k/w,h-1-k/w))*cell/10);
                before[k]=Mathf.Lerp(before[k],after[k],f);
            }
            for(int z=0;z<grid.rows;z++) for(int x=0;x<grid.columns;x++)
            {
                var tile=grid.At(x,grid.rows-1-z);
                var data=tile.terrainData;
                Undo.RegisterCompleteObjectUndo(data,"Level terrain under roads");
                float scale=data.size.y, y0=tile.transform.localPosition.y;
                var values=new float[n,n];
                for(int j=0;j<n;j++) for(int i=0;i<n;i++)
                    values[j,i]=Mathf.Clamp01((before[(z*quads+j)*w+x*quads+i]-y0)/scale);
                data.SetHeights(0,0,values);
                EditorUtility.SetDirty(data);
            }
            Undo.RecordObject(grid,"Level terrain under roads");
            grid.roadsLevelled=true;
            EditorUtility.SetDirty(grid);
        }

        sealed class Lane
        {
            public List<Vector3> line;
            public float[] profile, first;
            public float flat, bank, pull;
            /// <summary>Terrain heights within reach: nearest place on the line, and metres past its ends.</summary>
            public (int index,int segment,float t,float distance,float over)[] cells;

            public float Slope(int i)
            {
                int a=Mathf.Max(0,i-3), b=Mathf.Min(line.Count-1,i+3);
                return (profile[b]-profile[a])/Mathf.Max(.01f,Vector3.Distance(line[a],line[b]));
            }

            public void Reach(float cell,int w,int h)
            {
                bank=Mathf.Max(5,2*cell);
                float reach=flat+bank;
                var near=new Dictionary<int,(int index,int segment,float t,float distance,float over)>();
                for(int s=0;s+1<line.Count;s++)
                {
                    Vector3 a=line[s], d=line[s+1]-a;
                    float square=d.x*d.x+d.z*d.z;
                    if(square<=0) continue;
                    int i0=Mathf.Max(0,Mathf.CeilToInt((Mathf.Min(a.x,a.x+d.x)-reach)/cell)), i1=Mathf.Min(w-1,(int)((Mathf.Max(a.x,a.x+d.x)+reach)/cell));
                    int j0=Mathf.Max(0,Mathf.CeilToInt((Mathf.Min(a.z,a.z+d.z)-reach)/cell)), j1=Mathf.Min(h-1,(int)((Mathf.Max(a.z,a.z+d.z)+reach)/cell));
                    for(int j=j0;j<=j1;j++) for(int i=i0;i<=i1;i++)
                    {
                        float px=i*cell-a.x, pz=j*cell-a.z;
                        float free=(px*d.x+pz*d.z)/square, t=Mathf.Clamp01(free);
                        float dx=px-t*d.x, dz=pz-t*d.z, distance=Mathf.Sqrt(dx*dx+dz*dz);
                        int k=j*w+i;
                        if(distance>=reach || near.TryGetValue(k,out var known) && known.distance<=distance) continue;
                        // Past an end the grade goes on, so the next piece of the same street meets no plateau.
                        near[k]=(k,s,t,distance,(s==0 && free<0 || s+2==line.Count && free>1?free-t:0)*Mathf.Sqrt(square));
                    }
                }
                cells=new (int,int,float,float,float)[near.Count];
                near.Values.CopyTo(cells,0);
            }
        }

        /// <summary>Road heights smoothed along the line (Gaussian, sigma in metres). Past an end the profile continues by point
        /// reflection, which keeps the end height: consecutive pieces of one street stay joined.</summary>
        static float[] Profile(List<Vector3> line,Func<Vector3,float> height,float sigma)
        {
            const float step=1;
            var along=new float[line.Count];
            for(int i=1;i<line.Count;i++) along[i]=along[i-1]+Vector3.Distance(line[i-1],line[i]);
            int count=Mathf.Max(2,Mathf.CeilToInt(along[line.Count-1]/step)+1);
            float pitch=along[line.Count-1]/(count-1);
            var raw=new float[count];
            for(int i=0,s=0;i<count;i++)
            {
                float at=i*pitch;
                while(s+2<line.Count && along[s+1]<at) s++;
                raw[i]=height(Vector3.Lerp(line[s],line[s+1],Mathf.InverseLerp(along[s],along[s+1],at)));
            }
            int last=count-1, radius=Mathf.Min(last,Mathf.CeilToInt(3*sigma/pitch));
            var soft=new float[count];
            for(int i=0;i<count;i++)
            {
                float sum=0, all=0;
                for(int o=-radius;o<=radius;o++)
                {
                    int q=i+o;
                    float value=q<0?2*raw[0]-raw[-q]:q>last?2*raw[last]-raw[2*last-q]:raw[q];
                    float g=Mathf.Exp(-.5f*o*o*pitch*pitch/(sigma*sigma));
                    sum+=g*value; all+=g;
                }
                soft[i]=sum/all;
            }
            var result=new float[line.Count];
            for(int i=0;i<result.Length;i++)
            {
                float u=Mathf.Min(along[i]/pitch,last-.001f);
                result[i]=Mathf.Lerp(soft[(int)u],soft[(int)u+1],u-(int)u);
            }
            return result;
        }
    }
}
