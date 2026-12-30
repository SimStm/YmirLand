using System;
using System.Collections.Generic;
using System.Threading.Tasks;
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
        static void Level(City city,TerrainGrid grid,Func<double,double,Vector3> point,float side)
        {
            if(!LevelRoads || grid.roadsLevelled || ArcadeShapes(grid) || city.roads==null) return;
            var streets=Array.FindAll(city.roads,r=>r!=null && !r.bridge && !r.tunnel && r.@class!=null && Array.IndexOf(Streets,r.@class)>=0
                && r.xyz!=null && r.xyz.Length>=6 && r.xyz.Length%3==0 && r.width>0 && r.width<=200);
            if(streets.Length==0) return;
            foreach(var layer in new[]{"YmirLand City","YmirLand Roads","YmirLand Vegetation"})
                if(grid.transform.Find(layer))
                {
                    Debug.LogWarning("YmirLand: this terrain already has city layers, so the ground under the roads was not levelled. Import the terrain again to level it.");
                    return;
                }
            int n=grid.Samples, quads=n-1;
            int w=grid.columns*quads+1, h=grid.rows*quads+1;
            float cell=side/quads;
            var lanes=new List<Lane>();
            foreach(var road in streets)
            {
                var nodes=new List<Vector3>();
                for(int i=0;i<road.xyz.Length;i+=3)
                {
                    var node=point(road.xyz[i],road.xyz[i+2]);
                    if(nodes.Count==0 || Vector3.Distance(nodes[nodes.Count-1],node)>=.001f) nodes.Add(node);
                }
                var line=SmoothRoad(nodes,Pitch(side*grid.columns,cell));
                if(line.Count<2 || line.Count>100000) continue;
                // The flat part reaches one cell diagonal past the pavement: every height the pavement touches is level.
                var lane=new Lane{line=line,flat=road.width/2+.3f+1.42f*cell,pull=Array.IndexOf(Streets,road.@class)<Local?3:1};
                lanes.Add(lane);
            }
            ImportJob.Tell("level",.05);
            // Each street only reads the ground here, so they are worked out side by side; the sums below stay in order.
            Parallel.ForEach(lanes,lane=>lane.Reach(cell,w,h));
            // Only the ground near a street is held: a grid of 16,385 samples a side has 268 million heights.
            var sheet=new Sheet(w,h);
            foreach(var lane in lanes) for(int i=0;i<lane.cells.Length;i++) lane.cells[i].index=sheet.Add(lane.cells[i].index);
            var before=new float[sheet.Length];   // metres
            void Tiles(Action<Terrain,int,int> visit)
            {
                for(int z=0;z<grid.rows;z++) for(int x=0;x<grid.columns;x++)
                    if(sheet.Touches(x*quads,z*quads,n)) visit(grid.At(x,grid.rows-1-z),x*quads,z*quads);
            }
            Tiles((tile,x0,z0)=>
            {
                var values=TileSamples.Read(tile.terrainData,n);
                float scale=tile.terrainData.size.y, y0=tile.transform.localPosition.y;
                sheet.Each(x0,z0,n,(i,j,slot)=>before[slot]=y0+values[j,i]*scale);
            });

            // Streets negotiate one surface: each smooths its own profile, the surface takes the average weighted by
            // the distance to each centre line, and the profiles are read again from it. Where streets meet they end up
            // sharing one continuous shape, with no ruling street and no lip where the pavements overlap.
            var after=(float[])before.Clone();
            var weight=new float[before.Length]; var sum=new float[before.Length]; var bank=new float[before.Length];
            for(int round=0;round<10;round++)
            {
                ImportJob.Tell("level",.15+.08*round);
                Array.Clear(weight,0,weight.Length); Array.Clear(sum,0,sum.Length);
                var ground=round==0?before:after;
                float Height(Vector3 p)
                {
                    float u=Mathf.Clamp(p.x/cell,0,w-1), v=Mathf.Clamp(p.z/cell,0,h-1);
                    int i=Mathf.Min((int)u,w-2), j=Mathf.Min((int)v,h-2); u-=i; v-=j;
                    return Mathf.Lerp(Mathf.Lerp(ground[sheet.At(i,j)],ground[sheet.At(i+1,j)],u),
                        Mathf.Lerp(ground[sheet.At(i,j+1)],ground[sheet.At(i+1,j+1)],u),v);
                }
                Parallel.ForEach(lanes,lane=>
                {
                    lane.profile=Profile(lane.line,Height,10);
                    if(round==0) lane.first=lane.profile;   // a pull to it limits how deep repeated smoothing cuts
                    else for(int i=0;i<lane.first.Length;i++) lane.profile[i]=Mathf.Lerp(lane.profile[i],lane.first[i],.1f);
                });
                foreach(var lane in lanes)
                {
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
            Tiles((tile,x0,z0)=>
            {
                var data=tile.terrainData;
                float scale=data.size.y, y0=tile.transform.localPosition.y;
                var values=TileSamples.Read(data,n);
                bool changed=false;
                sheet.Each(x0,z0,n,(i,j,slot)=>
                {
                    if(bank[slot]<=0) return;
                    int u=x0+i, v=z0+j;
                    float f=1;
                    if(grid.worldMode)   // neighbouring world cells must keep identical borders
                        f=Mathf.SmoothStep(0,1,Mathf.Min(Mathf.Min(u,w-1-u),Mathf.Min(v,h-1-v))*cell/10);
                    values[j,i]=Mathf.Clamp01((Mathf.Lerp(before[slot],after[slot],f)-y0)/scale);
                    changed=true;
                });
                if(!changed) return;
                Undo.RegisterCompleteObjectUndo(data,"Level terrain under roads");
                TileSamples.Write(data,n,values);
                EditorUtility.SetDirty(data);
            });
            Undo.RecordObject(grid,"Level terrain under roads");
            grid.roadsLevelled=true;
            EditorUtility.SetDirty(grid);
        }

        /// <summary>The samples of a large grid that are in use, in blocks of 64 by 64.</summary>
        sealed class Sheet
        {
            const int Bits=6, Block=1<<Bits;
            readonly int w, across, down;
            readonly int[] blocks;   // one more than the place of each block in the arrays; zero when it is not held
            int held;

            public Sheet(int w,int h)
            {
                this.w=w;
                across=(w-1>>Bits)+1; down=(h-1>>Bits)+1;
                blocks=new int[across*down];
            }

            public int Length => held*Block*Block;

            /// <summary>Holds the block of a sample, given by its place in the whole grid. Returns its place in the arrays.</summary>
            public int Add(long index)
            {
                int i=(int)(index%w), j=(int)(index/w), b=(j>>Bits)*across+(i>>Bits);
                if(blocks[b]==0) blocks[b]=++held;
                return At(i,j);
            }

            public int At(int i,int j) =>
                (blocks[(j>>Bits)*across+(i>>Bits)]-1)*Block*Block+(j&Block-1)*Block+(i&Block-1);

            public bool Touches(int x0,int z0,int n)
            {
                for(int j=z0>>Bits;j<=z0+n-1>>Bits;j++) for(int i=x0>>Bits;i<=x0+n-1>>Bits;i++) if(blocks[j*across+i]>0) return true;
                return false;
            }

            /// <summary>Every held sample of a tile: its column and row in the tile, and its place in the arrays.</summary>
            public void Each(int x0,int z0,int n,Action<int,int,int> visit)
            {
                for(int bj=z0>>Bits;bj<=z0+n-1>>Bits;bj++) for(int bi=x0>>Bits;bi<=x0+n-1>>Bits;bi++)
                {
                    if(blocks[bj*across+bi]==0) continue;
                    int i1=Mathf.Min((bi+1)*Block,x0+n), j1=Mathf.Min((bj+1)*Block,z0+n);
                    for(int j=Mathf.Max(bj*Block,z0);j<j1;j++) for(int i=Mathf.Max(bi*Block,x0);i<i1;i++) visit(i-x0,j-z0,At(i,j));
                }
            }
        }

        sealed class Lane
        {
            public List<Vector3> line;
            public float[] profile, first;
            public float flat, bank, pull;
            /// <summary>Terrain heights within reach: nearest place on the line, and metres past its ends.</summary>
            public (long index,int segment,float t,float distance,float over)[] cells;   // a grid of 65,537 samples a side has more than an int counts

            public float Slope(int i)
            {
                int a=Mathf.Max(0,i-3), b=Mathf.Min(line.Count-1,i+3);
                return (profile[b]-profile[a])/Mathf.Max(.01f,Vector3.Distance(line[a],line[b]));
            }

            public void Reach(float cell,int w,int h)
            {
                bank=Mathf.Max(5,2*cell);
                float reach=flat+bank;
                var near=new Dictionary<long,(long index,int segment,float t,float distance,float over)>();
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
                        long k=(long)j*w+i;
                        if(distance>=reach || near.TryGetValue(k,out var known) && known.distance<=distance) continue;
                        // Past an end the grade goes on, so the next piece of the same street meets no plateau.
                        near[k]=(k,s,t,distance,(s==0 && free<0 || s+2==line.Count && free>1?free-t:0)*Mathf.Sqrt(square));
                    }
                }
                cells=new (long,int,float,float,float)[near.Count];
                near.Values.CopyTo(cells,0);
            }
        }

        /// <summary>Road heights smoothed along the line (Gaussian, sigma in metres). Past an end the profile continues by point
        /// reflection, which keeps the end height: consecutive pieces of one street stay joined.</summary>
        internal static float[] Profile(List<Vector3> line,Func<Vector3,float> height,float sigma)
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
            var bell=new float[radius+1];
            for(int o=0;o<=radius;o++) bell[o]=Mathf.Exp(-.5f*o*o*pitch*pitch/(sigma*sigma));
            for(int i=0;i<count;i++)
            {
                float sum=0, all=0;
                for(int o=-radius;o<=radius;o++)
                {
                    int q=i+o;
                    float value=q<0?2*raw[0]-raw[-q]:q>last?2*raw[last]-raw[2*last-q]:raw[q];
                    float g=bell[o<0?-o:o];
                    sum+=g*value; all+=g;
                }
                soft[i]=sum/all;
            }
            var result=new float[line.Count];
            for(int i=0;i<result.Length;i++)
            {
                // The index is limited, not the number: on a road of 8 km a float has no room left for "a little less".
                float u=along[i]/pitch; int at=Mathf.Min((int)u,last-1);
                result[i]=Mathf.Lerp(soft[at],soft[at+1],u-at);
            }
            return result;
        }
    }
}
