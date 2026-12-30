using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>Changes the heights of a grid as one surface: tiles that were not chosen keep their borders, and the change
    /// fades towards them.</summary>
    public static class GridHeights
    {
        /// <summary>Heights in meters of the tiles a change needs, read once.</summary>
        sealed class Sheet
        {
            readonly TerrainGrid grid; readonly Dictionary<int,float[,]> read=new Dictionary<int,float[,]>();
            public readonly int n;
            public Sheet(TerrainGrid grid) { this.grid=grid; n=grid.Samples; }
            public float[,] this[int tile]
            {
                get
                {
                    if(read.TryGetValue(tile,out var known)) return known;
                    var data=grid.tiles[tile].terrainData; var values=TileSamples.Read(data,n); float tall=data.size.y, low=grid.transform.position.y;
                    Parallel.For(0,n,y=> { for(int x=0;x<n;x++) values[y,x]=values[y,x]*tall+low; });
                    return read[tile]=values;
                }
            }
            /// <summary>Points around a tile too: from its neighbours, and past the edge of the grid the edge again.</summary>
            public float[,] Around(int tile,int margin)
            {
                int side=n+2*margin, column=tile%grid.columns, up=grid.rows-1-tile/grid.columns, step=n-1;
                var all=new float[side,side];
                int wide=grid.columns*step, tall=grid.rows*step;
                var from=new Dictionary<int,float[,]>();
                for(int row=Mathf.Max(0,up-(margin+step-1)/step);row<=Mathf.Min(grid.rows-1,up+(margin+step-1)/step);row++)
                    for(int x=Mathf.Max(0,column-(margin+step-1)/step);x<=Mathf.Min(grid.columns-1,column+(margin+step-1)/step);x++)
                    { int t=(grid.rows-1-row)*grid.columns+x; from[t]=this[t]; }
                Parallel.For(0,side,y=>
                {
                    int gy=Mathf.Clamp(up*step+y-margin,0,tall), row=Mathf.Min(gy/step,grid.rows-1);
                    for(int x=0;x<side;x++)
                    {
                        int gx=Mathf.Clamp(column*step+x-margin,0,wide), col=Mathf.Min(gx/step,grid.columns-1);
                        all[y,x]=from[(grid.rows-1-row)*grid.columns+col][gy-row*step,gx-col*step];
                    }
                });
                return all;
            }
        }

        public static float Spacing(TerrainGrid grid) => grid.tiles[0].terrainData.size.x/(grid.Samples-1);

        /// <summary>Lowest and highest ground, in meters of the world.</summary>
        public static Vector2 Extremes(TerrainGrid grid)
        {
            var found=new Vector2(float.MaxValue,float.MinValue);
            foreach(var tile in grid.tiles) { var b=tile.terrainData.bounds; found.x=Mathf.Min(found.x,b.min.y); found.y=Mathf.Max(found.y,b.max.y); }
            return found+Vector2.one*grid.transform.position.y;
        }

        public static void Move(TerrainGrid grid,ICollection<int> tiles,float meters,float fade) => Change(grid,tiles,fade,"Move ground",(h,_)=>h+meters);
        public static void Scale(TerrainGrid grid,ICollection<int> tiles,float times,float around,float fade) => Change(grid,tiles,fade,"Scale heights",(h,_)=>around+(h-around)*times);
        public static void Flatten(TerrainGrid grid,ICollection<int> tiles,float height,float share,float fade) => Change(grid,tiles,fade,"Flatten ground",(h,_)=>Mathf.Lerp(h,height,share));

        /// <summary>Averages the ground over a radius in meters. Three passes of a box are close to a bell curve.</summary>
        public static void Smooth(TerrainGrid grid,ICollection<int> tiles,float radius,float share,float fade)
        {
            int reach=Mathf.Max(1,Mathf.RoundToInt(radius/Spacing(grid)/2));
            var sheet=new Sheet(grid);
            int n=sheet.n;
            Change(grid,tiles,fade,"Smooth ground",(h,soft)=>Mathf.Lerp(h,soft,share),tile=>
            {
                var all=sheet.Around(tile,reach*3);
                for(int pass=0;pass<3;pass++) { all=Box(all,reach); all=Box(all,reach); }
                var middle=new float[n,n];
                Parallel.For(0,n,y=> { for(int x=0;x<n;x++) middle[y,x]=all[y+reach*3,x+reach*3]; });
                return middle;
            },sheet);
        }

        /// <summary>Mean along the rows, turned: twice gives both directions.</summary>
        static float[,] Box(float[,] a,int reach)
        {
            int h=a.GetLength(0), w=a.GetLength(1);
            var turned=new float[w,h];
            Parallel.For(0,h,y=>
            {
                double sum=0;
                for(int x=-reach;x<=reach;x++) sum+=a[y,Mathf.Clamp(x,0,w-1)];
                for(int x=0;x<w;x++)
                {
                    turned[x,y]=(float)(sum/(2*reach+1));
                    sum+=a[y,Mathf.Min(w-1,x+reach+1)]-a[y,Mathf.Max(0,x-reach)];
                }
            });
            return turned;
        }

        /// <summary>Lays a heightmap over the rectangle of the chosen tiles. values: rows from south to north, in meters.</summary>
        public static void Replace(TerrainGrid grid,ICollection<int> tiles,float[,] values,float fade)
        {
            int n=grid.Samples, left=tiles.Min(t=>t%grid.columns), right=tiles.Max(t=>t%grid.columns),
                bottom=tiles.Min(t=>grid.rows-1-t/grid.columns), top=tiles.Max(t=>grid.rows-1-t/grid.columns);
            int h=values.GetLength(0), w=values.GetLength(1);
            Change(grid,tiles,fade,"Replace heights",(_,other)=>other,tile=>
            {
                var part=new float[n,n];
                int column=tile%grid.columns-left, row=grid.rows-1-tile/grid.columns-bottom;
                Parallel.For(0,n,y=> { for(int x=0;x<n;x++) part[y,x]=Read(values,(double)(column*(n-1)+x)/((right-left+1)*(n-1))*(w-1),(double)(row*(n-1)+y)/((top-bottom+1)*(n-1))*(h-1)); });
                return part;
            });
        }

        internal static float Read(float[,] a,double x,double y)
        {
            int x0=Math.Min((int)x,a.GetLength(1)-2), y0=Math.Min((int)y,a.GetLength(0)-2); float u=(float)(x-x0), v=(float)(y-y0);
            return Mathf.Lerp(Mathf.Lerp(a[y0,x0],a[y0,x0+1],u),Mathf.Lerp(a[y0+1,x0],a[y0+1,x0+1],u),v);
        }

        static void Free(TerrainGrid grid)
        {
            if(grid.tiles.Any(t=>!t || !t.terrainData)) throw new InvalidDataException("The grid has tiles missing.");
            if(CityImporter.ArcadeShapes(grid)) throw new InvalidDataException("A road network of Arcade Road Builder shapes this terrain. Change the ground first, then import the roads.");
        }

        static void Change(TerrainGrid grid,ICollection<int> tiles,float fade,string name,Func<float,float,float> change,Func<int,float[,]> second=null,Sheet sheet=null)
        {
            Free(grid);
            if(tiles.Count==0) throw new InvalidDataException("Choose at least one tile.");
            sheet=sheet??new Sheet(grid);
            int n=sheet.n; float size=grid.tiles[0].terrainData.size.x;
            var made=new Dictionary<int,float[,]>();
            float low=float.MaxValue, high=float.MinValue;
            using var job=new ImportJob(name,new ImportJob.Stage(name,"heights.change",tiles.Count*(double)n*n/1e6,.15),new ImportJob.Stage("Writing tiles","heights.write",tiles.Count*(double)n*n/1e6,.1));
            job.Begin("heights.change");
            int done=0;
            foreach(int tile in tiles)
            {
                job.Step((double)done++/tiles.Count);
                var before=sheet[tile]; var other=second?.Invoke(tile); var after=new float[n,n];
                // Where a neighbour stays, nothing may move on the shared border.
                var still=new List<Vector2>();
                int column=tile%grid.columns, up=grid.rows-1-tile/grid.columns;
                for(int dy=-1;dy<=1;dy++) for(int dx=-1;dx<=1;dx++)
                {
                    int x=column+dx, y=up+dy;
                    if((dx!=0 || dy!=0) && x>=0 && y>=0 && x<grid.columns && y<grid.rows && !tiles.Contains((grid.rows-1-y)*grid.columns+x)) still.Add(new Vector2(dx,dy));
                }
                var locked=new object();
                Parallel.For(0,n,()=>new Vector2(float.MaxValue,float.MinValue),(y,_,range)=>
                {
                    for(int x=0;x<n;x++)
                    {
                        float near=float.MaxValue, px=(float)x/(n-1)*size, py=(float)y/(n-1)*size;
                        foreach(var s in still)
                        {
                            float ex=s.x<0?px:s.x>0?size-px:0, ey=s.y<0?py:s.y>0?size-py:0;
                            near=Mathf.Min(near,Mathf.Sqrt(ex*ex+ey*ey));
                        }
                        float weight=still.Count==0?1:Mathf.SmoothStep(0,1,near/Mathf.Max(fade,1e-3f)), h=before[y,x];
                        if(weight>0) h=Mathf.Lerp(h,change(h,other!=null?other[y,x]:0),weight);
                        after[y,x]=h; range.x=Mathf.Min(range.x,h); range.y=Mathf.Max(range.y,h);
                    }
                    return range;
                },range=> { lock(locked) { low=Mathf.Min(low,range.x); high=Mathf.Max(high,range.y); } });
                made[tile]=after;
            }
            float floor=grid.transform.position.y, tall=grid.tiles[0].terrainData.size.y;
            bool grow=low<floor || high>floor+tall;
            var touched=grow?Enumerable.Range(0,grid.tiles.Length).ToList():tiles.ToList();
            GridHistory.Record(grid,touched.Select(t=>grid.tiles[t]),name);
            job.Begin("heights.write");
            if(grow)
            {   // The new ground does not fit in the range of the terrain: all the tiles get a larger one, at their present heights.
                float from=Mathf.Min(floor,low), to=Mathf.Max(floor+tall,high);
                foreach(int t in touched) if(!made.ContainsKey(t)) made[t]=sheet[t];
                var at=grid.transform.position; at.y=floor=from; grid.transform.position=at; tall=Mathf.Max(1e-3f,to-from);
                foreach(int t in touched) { var data=grid.tiles[t].terrainData; data.size=new Vector3(data.size.x,tall,data.size.z); }
            }
            done=0;
            foreach(int t in touched)
            {
                job.Step((double)done++/touched.Count);
                var values=made[t];
                Parallel.For(0,n,y=> { for(int x=0;x<n;x++) values[y,x]=Mathf.Clamp01((values[y,x]-floor)/tall); });
                var data=grid.tiles[t].terrainData;
                TileSamples.Write(data,n,values); EditorUtility.SetDirty(data);
                made[t]=null;
            }
            Weld(grid,0,false);
            foreach(int t in touched) AssetDatabase.SaveAssetIfDirty(grid.tiles[t].terrainData);
            UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(grid.gameObject.scene);
            job.Finish();
        }

        public struct Seams { public float worst; public int open, borders; public float paint; }

        /// <summary>The largest step between neighbours in meters, how many borders have one, and the largest difference of paint (0 to 1).</summary>
        public static Seams Check(TerrainGrid grid)
        {
            var found=new Seams();
            Borders(grid,(a,b,east)=>
            {
                found.borders++;
                var one=Edge(a,east,true); var two=Edge(b,east,false);
                float worst=Apart(one,two);
                if(worst>0) found.open++;
                found.worst=Mathf.Max(found.worst,worst);
                var p=Paint(a,east,true); var q=Paint(b,east,false);
                if(a.terrainData.terrainLayers.SequenceEqual(b.terrainData.terrainLayers) && p.Length==q.Length)
                    for(int i=0;i<p.GetLength(0);i++) for(int j=0;j<p.GetLength(1);j++) for(int k=0;k<p.GetLength(2);k++) found.paint=Mathf.Max(found.paint,Mathf.Abs(p[i,j,k]-q[i,j,k]));
            });
            return found;
        }

        /// <summary>The largest step along a border, at the samples both sides have.</summary>
        static float Apart(float[] one,float[] two)
        {
            int few=Mathf.Min(one.Length,two.Length)-1, a=(one.Length-1)/few, b=(two.Length-1)/few;
            return Enumerable.Range(0,few+1).Max(k=>Mathf.Abs(one[k*a]-two[k*b]));
        }

        static void Borders(TerrainGrid grid,Action<Terrain,Terrain,bool> visit)
        {
            for(int row=0;row<grid.rows;row++) for(int x=0;x<grid.columns;x++)
            {
                if(x+1<grid.columns) visit(grid.At(x,row),grid.At(x+1,row),true);
                if(row>0) visit(grid.At(x,row),grid.At(x,row-1),false);   // north of it
            }
        }

        static RectInt Side(int n,bool east,bool first) => east?new RectInt(first?n-1:0,0,1,n):new RectInt(0,first?n-1:0,n,1);
        static float[] Edge(Terrain tile,bool east,bool first)
        {
            var data=tile.terrainData; var r=Side(data.heightmapResolution,east,first);
            float low=tile.transform.position.y, tall=data.size.y;
            return data.GetHeights(r.x,r.y,r.width,r.height).Cast<float>().Select(v=>v*tall+low).ToArray();
        }
        static float[,,] Paint(Terrain tile,bool east,bool first)
        {
            var data=tile.terrainData; var r=Side(data.alphamapResolution,east,first);
            return data.GetAlphamaps(r.x,r.y,r.width,r.height);
        }

        /// <summary>Joins neighbours that do not meet: both take the height halfway, and the correction fades over some
        /// meters on each side. The paint of the borders meets halfway too. Returns how many borders changed.</summary>
        public static int Weld(TerrainGrid grid,float fade,bool record=true)
        {
            Free(grid);
            int n=grid.Samples;
            if(grid.tiles.Any(t=>(n-1)%(t.terrainData.heightmapResolution-1)!=0 || t.terrainData.size!=grid.tiles[0].terrainData.size)) throw new InvalidDataException("The tiles have different sizes or numbers of samples.");
            var seams=Check(grid);
            if(seams.open==0 && seams.paint<1.5f/255) { grid.Connect(); return 0; }
            if(record) GridHistory.Record(grid,grid.tiles,"Weld seams");
            int reach=Mathf.Clamp(Mathf.RoundToInt(fade/Spacing(grid)),0,(n-1)/2);
            int changed=0;
            // The agreed height of every point on a line between tiles: the mean of the two or four tiles that share it.
            float Shared(int gx,int gy)
            {
                float sum=0, guess=0; int count=0, guesses=0;
                for(int dy=0;dy<2;dy++) for(int dx=0;dx<2;dx++)
                {
                    int col=(gx-dx)<0?-1:(gx-dx)/(n-1), row=(gy-dy)<0?-1:(gy-dy)/(n-1);
                    if(dx==1 && gx%(n-1)!=0 || dy==1 && gy%(n-1)!=0 || col<0 || row<0 || col>=grid.columns || row>=grid.rows) continue;
                    var side=edges[(grid.rows-1-row)*grid.columns+col]; int x=gx-col*(n-1), y=gy-row*(n-1);
                    if(side.Knows(x,y)) { sum+=side.At(x,y); count++; } else { guess+=side.At(x,y); guesses++; }
                }
                return count>0?sum/count:guess/guesses;   // between the few samples of a sea tile, its neighbour knows better
            }
            for(int t=0;t<grid.tiles.Length;t++) edges[t]=new Rim(grid.tiles[t].terrainData,n);
            for(int t=0;t<grid.tiles.Length;t++)
            {
                int column=t%grid.columns, up=grid.rows-1-t/grid.columns;
                var rim=edges[t];
                float[] Off(Func<int,(int x,int y)> place) => Enumerable.Range(0,n).Select(k=> { var p=place(k); return !rim.Knows(p.x,p.y)?0:Shared(column*(n-1)+p.x,up*(n-1)+p.y)-rim.At(p.x,p.y); }).ToArray();
                var west=Off(k=>(0,k)); var east=Off(k=>(n-1,k)); var south=Off(k=>(k,0)); var north=Off(k=>(k,n-1));
                if(west.Concat(east).Concat(south).Concat(north).All(v=>v==0)) continue;
                changed++;
                if(rim.few) { rim.few=false; west=Off(k=>(0,k)); east=Off(k=>(n-1,k)); south=Off(k=>(k,0)); north=Off(k=>(k,n-1)); rim.few=true; }
                var data=grid.tiles[t].terrainData; var values=TileSamples.Read(data,n);
                Parallel.For(0,n,y=>
                {
                    for(int x=0;x<n;x++)
                    {
                        float Near(int d) => d==0?1:d>=reach?0:Mathf.SmoothStep(1,0,(float)d/reach);
                        float a=Near(x), b=Near(n-1-x), c=Near(y), d=Near(n-1-y), most=Mathf.Max(Mathf.Max(a,b),Mathf.Max(c,d));
                        if(most<=0) continue;
                        // Each side pulls by how near it is. On a border only that border counts.
                        float A=a>=1?1e6f:a, B=b>=1?1e6f:b, C=c>=1?1e6f:c, D=d>=1?1e6f:d;
                        values[y,x]+=(A*west[y]+B*east[y]+C*south[x]+D*north[x])/(A+B+C+D)*most;
                    }
                });
                // The borders exactly, so that both sides are the same number.
                for(int k=0;k<n;k++)
                {
                    values[k,0]=Shared(column*(n-1),up*(n-1)+k); values[k,n-1]=Shared((column+1)*(n-1),up*(n-1)+k);
                    values[0,k]=Shared(column*(n-1)+k,up*(n-1)); values[n-1,k]=Shared(column*(n-1)+k,(up+1)*(n-1));
                }
                TileSamples.Write(data,n,values); EditorUtility.SetDirty(data);
            }
            edges.Clear();
            Borders(grid,(a,b,east)=>
            {
                if(!a.terrainData.terrainLayers.SequenceEqual(b.terrainData.terrainLayers) || a.terrainData.alphamapResolution!=b.terrainData.alphamapResolution) return;
                var p=Paint(a,east,true); var o=Paint(b,east,false); float worst=0;
                for(int i=0;i<p.GetLength(0);i++) for(int j=0;j<p.GetLength(1);j++) for(int k=0;k<p.GetLength(2);k++) { worst=Mathf.Max(worst,Mathf.Abs(p[i,j,k]-o[i,j,k])); p[i,j,k]=(p[i,j,k]+o[i,j,k])/2; }
                if(worst<1.5f/255) return;
                var r=Side(a.terrainData.alphamapResolution,east,true); var s=Side(b.terrainData.alphamapResolution,east,false);
                a.terrainData.SetAlphamaps(r.x,r.y,p); b.terrainData.SetAlphamaps(s.x,s.y,p);
                EditorUtility.SetDirty(a.terrainData); EditorUtility.SetDirty(b.terrainData);
            });
            grid.Connect();
            if(record) { AssetDatabase.SaveAssets(); UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(grid.gameObject.scene); }
            return changed;
        }

        /// <summary>The four borders of a tile as they were before the weld, from 0 to 1.</summary>
        sealed class Rim
        {
            readonly float[,] west, east, south, north; readonly int n, step; public bool few;
            public Rim(TerrainData data,int n)
            {
                this.n=n; step=(n-1)/(data.heightmapResolution-1); few=step>1;
                if(!few) { west=data.GetHeights(0,0,1,n); east=data.GetHeights(n-1,0,1,n); south=data.GetHeights(0,0,n,1); north=data.GetHeights(0,n-1,n,1); return; }
                var all=TileSamples.Read(data,n);
                west=new float[n,1]; east=new float[n,1]; south=new float[1,n]; north=new float[1,n];
                for(int k=0;k<n;k++) { west[k,0]=all[k,0]; east[k,0]=all[k,n-1]; south[0,k]=all[0,k]; north[0,k]=all[n-1,k]; }
            }
            /// <summary>Whether the tile has a sample of its own here.</summary>
            public bool Knows(int x,int y) => !few || x%step==0 && y%step==0;
            public float At(int x,int y) => x==0?west[y,0]:x==n-1?east[y,0]:y==0?south[0,x]:north[0,x];
        }
        static readonly Dictionary<int,Rim> edges=new Dictionary<int,Rim>();
    }
}
