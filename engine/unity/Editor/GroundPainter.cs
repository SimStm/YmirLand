using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>What a repaint has to know to leave alone what was painted by hand: a number for each block of 8 by 8 points
    /// that this package painted. A block with another number was changed by someone.</summary>
    sealed class PaintMemory : ScriptableObject
    {
        [Serializable] public sealed class Tile { public int resolution; public uint[] blocks; }
        public Tile[] tiles;
        public const int Block=8;

        public static PaintMemory Of(TerrainGrid grid,bool make)
        {
            string path=Ground.Folder(grid.tiles[0])+"/Painted.asset";
            var memory=AssetDatabase.LoadAssetAtPath<PaintMemory>(path);
            if(!memory && make) AssetDatabase.CreateAsset(memory=CreateInstance<PaintMemory>(),path);
            if(memory && (memory.tiles==null || memory.tiles.Length!=grid.tiles.Length)) memory.tiles=new Tile[grid.tiles.Length];
            return memory;
        }

        /// <summary>The layers count by their names, so that a new order of the same painting is no change.</summary>
        public static uint[] Numbers(float[,,] maps,TerrainLayer[] layers)
        {
            int n=maps.GetLength(0), across=(n+Block-1)/Block;
            var names=layers.Select(l=>(uint)Animator.StringToHash(l?AssetDatabase.GetAssetPath(l):"")|1).ToArray();
            var found=new uint[across*across];
            Parallel.For(0,across,by=>
            {
                for(int bx=0;bx<across;bx++)
                {
                    uint sum=0;
                    for(int y=by*Block;y<Mathf.Min(n,by*Block+Block);y++) for(int x=bx*Block;x<Mathf.Min(n,bx*Block+Block);x++)
                        for(int k=0;k<names.Length;k++)
                        {
                            uint w=(uint)(maps[y,x,k]*255+.5f);
                            if(w>0) unchecked { sum+=(w*names[k]^(uint)(y*31+x+1)*2654435761u)*16777619u; }
                        }
                    found[by*across+bx]=sum;
                }
            });
            return found;
        }
    }

    /// <summary>Paints a grid with the rules of a <see cref="GroundSet"/>, as one surface.</summary>
    public static class GroundPainter
    {
        /// <summary>One tile while it is painted: everything the rules ask about, readable from any thread.</summary>
        sealed class Site
        {
            public int tile, n; public float size, low; public float[,] steep, heights; public Color32[] colours; public Vector2 origin;
        }

        static float Fade(float from,float to,float x) { x=Mathf.Clamp01((x-from)/Mathf.Max(1e-4f,to-from)); return x*x*(3-2*x); }

        static Site Look(TerrainGrid grid,GroundSet set,int tile,int n)
        {
            var data=grid.tiles[tile].terrainData;
            var site=new Site{tile=tile,n=n,size=data.size.x,low=grid.tiles[tile].transform.position.y,steep=new float[n,n],heights=data.GetInterpolatedHeights(0,0,n,n,1f/(n-1),1f/(n-1)),
                origin=new Vector2(tile%grid.columns,grid.rows-1-tile/grid.columns)*data.size.x};
            for(int v=0;v<n;v++) for(int u=0;u<n;u++) site.steep[v,u]=data.GetSteepness((float)u/(n-1),(float)v/(n-1));
            if(set.source==GroundSet.Source.Colours) site.colours=Colours(grid,set,tile,n);
            return site;
        }

        /// <summary>The picture over the tile, averaged to one colour for each painted point.</summary>
        static Color32[] Colours(TerrainGrid grid,GroundSet set,int tile,int n)
        {
            var picture=set.picture?set.picture:Ground.PictureOf(grid.tiles[tile])?.diffuseTexture;
            if(!picture) throw new InvalidDataException(grid.tiles[tile].name+" has no picture. Choose one for the whole grid, or paint from the land classes.");
            Vector2 scale=Vector2.one, offset=Vector2.zero;
            if(set.picture) { scale=new Vector2(1f/grid.columns,1f/grid.rows); offset=new Vector2(tile%grid.columns*scale.x,(grid.rows-1-tile/grid.columns)*scale.y); }
            var target=RenderTexture.GetTemporary(n,n,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
            var before=RenderTexture.active;
            var read=new Texture2D(n,n,TextureFormat.RGB24,false);
            try
            {
                Graphics.Blit(picture,target,scale,offset);
                RenderTexture.active=target;
                read.ReadPixels(new Rect(0,0,n,n),0,0,false);
                return read.GetPixels32();
            }
            finally { RenderTexture.active=before; RenderTexture.ReleaseTemporary(target); UnityEngine.Object.DestroyImmediate(read); }
        }

        /// <summary>How much of each rule there is at each point of a tile. They sum to one.</summary>
        static float[,,] Weights(GroundSet set,List<GroundSet.Rule> rules,LandMap land,Site site)
        {
            int n=site.n, count=rules.Count;
            var all=new float[n,n,count];
            byte[] cells=land?land.Cells:null;
            int m=land?land.resolution:0;
            float near=Mathf.Max(site.size/(n-1),set.border*.5f);
            // For each class, the rules that want it.
            var wanted=new List<int>[32];
            for(int id=0;id<32;id++) { wanted[id]=new List<int>(); for(int i=0;i<count;i++) if(rules[i].Has(id)) wanted[id].Add(i); }
            Parallel.For(0,n,()=>new float[count],(v,_,w)=>
            {
                for(int u=0;u<n;u++)
                {
                    Array.Clear(w,0,count);
                    float px=(float)u/(n-1), py=(float)v/(n-1), height=site.low+site.heights[v,u], slope=site.steep[v,u];
                    if(set.source==GroundSet.Source.LandClasses)
                    {
                        // The place is moved a little by noise, so that a border is ragged instead of a stair of cells. It is
                        // counted over the whole grid: neighbours agree on their shared side.
                        float gx=site.origin.x+px*site.size, gy=site.origin.y+py*site.size;
                        float Wave(float seed) => (Mathf.PerlinNoise(gx*.043f+seed,gy*.043f+seed*.7f)-.5f)*1.3f+(Mathf.PerlinNoise(gx*.19f+seed,gy*.19f)-.5f)*.7f;
                        float mx=gx+Wave(17.3f)*set.ragged*2-site.origin.x, my=gy+Wave(91.7f)*set.ragged*2-site.origin.y;
                        // Five reads around the place make the border as wide as asked.
                        for(int s=0;s<5;s++)
                        {
                            float x=(mx+(s==1?near:s==2?-near:0))/site.size*(m-1), y=(my+(s==3?near:s==4?-near:0))/site.size*(m-1);
                            x=Mathf.Clamp(x,0,m-1); y=Mathf.Clamp(y,0,m-1);
                            int x0=Mathf.Min((int)x,m-2), y0=Mathf.Min((int)y,m-2); float fx=x-x0, fy=y-y0;
                            for(int c=0;c<4;c++)
                            {
                                float part=((c&1)==0?1-fx:fx)*(c<2?1-fy:fy);
                                if(part<=0) continue;
                                foreach(int i in wanted[cells[(site.tile*m+(m-1-y0-(c>>1)))*m+x0+(c&1)]&31]) w[i]+=part*.2f;
                            }
                        }
                    }
                    else
                    {
                        var c=site.colours[v*n+u];
                        float r=c.r/255f, g=c.g/255f, b=c.b/255f, light=Mathf.Max(.02f,(r+g+b)/3), dark=Mathf.Max(.1f,light);
                        for(int i=0;i<count;i++)
                        {
                            var like=rules[i].colour; float other=Mathf.Max(.02f,(like.r+like.g+like.b)/3), d=light-other;
                            // The hue is compared at equal light, or a wood in the shade would pass for grey stone.
                            float dr=(r-light)/dark-(like.r/other-1), dg=(g-light)/dark-(like.g/other-1), db=(b-light)/dark-(like.b/other-1);
                            w[i]=Mathf.Exp(-(dr*dr+dg*dg+db*db+d*d*1.5f)/(rules[i].tolerance*rules[i].tolerance))+1e-9f;
                        }
                    }
                    float sum=0, over=0;
                    for(int i=0;i<count;i++)
                    {
                        var rule=rules[i];
                        float fits=Fade(rule.lowest-10,rule.lowest+10,height)*(1-Fade(rule.highest-10,rule.highest+10,height))
                            *(rule.gentlest<=0?1:Fade(rule.gentlest-5,rule.gentlest+5,slope))*(rule.steepest>=90?1:1-Fade(rule.steepest-5,rule.steepest+5,slope));
                        if(rule.onTop) { w[i]=set.source==GroundSet.Source.LandClasses?Mathf.Max(fits,w[i]):fits; w[i]*=1-over; over+=w[i]; }
                        else sum+=w[i]*=fits*rule.strength;
                    }
                    if(sum<=1e-8f)
                    {   // No rule wants this place: the first one that lies below the others takes it.
                        for(int i=0;i<count;i++) if(!rules[i].onTop) { w[i]=sum=1; break; }
                        if(sum<=1e-8f && over<=0) { w[0]=over=1; }
                    }
                    for(int i=0;i<count;i++) all[v,u,i]=rules[i].onTop?w[i]/(sum>0?1:over):w[i]/sum*(1-over);
                }
                return w;
            },_=>{});
            return all;
        }

        static void Ready(TerrainGrid grid,GroundSet set,LandMap land,List<GroundSet.Rule> rules)
        {
            if(!grid || grid.tiles==null || grid.tiles.Length==0 || grid.tiles.Any(t=>!t || !t.terrainData)) throw new InvalidDataException("The grid has tiles missing.");
            if(rules.Count==0) throw new InvalidDataException("Turn on at least one texture.");
            if(set.source==GroundSet.Source.LandClasses)
            {
                if(!land) throw new InvalidDataException("This terrain came without land classes. Export it again from YmirLand with them, or paint from colours.");
                if(land.columns!=grid.columns || land.rows!=grid.rows) throw new InvalidDataException("The land classes belong to another grid.");
            }
        }

        /// <summary>Writes the options down before anything else is saved. Unity may read an asset again from its file while
        /// others are made, and options that a script had set without marking them would go back to the old ones.</summary>
        static void Keep(GroundSet set)
        {
            if(!EditorUtility.IsPersistent(set)) return;
            EditorUtility.SetDirty(set); AssetDatabase.SaveAssetIfDirty(set);
        }

        static int Points(TerrainGrid grid,GroundSet set) => Mathf.Clamp(Mathf.ClosestPowerOfTwo(Mathf.CeilToInt(grid.tiles[0].terrainData.size.x/set.spacing)),64,1024);

        /// <summary>Paints the tiles (all of them when null). Places painted by hand since the last time stay as they are.</summary>
        /// <returns>The share of the points that were left alone because someone painted them.</returns>
        public static float Paint(TerrainGrid grid,GroundSet set,ICollection<int> only=null,bool keepHandWork=true)
        {
            Keep(set);
            var land=LandMap.Of(grid);
            var rules=set.rules.Where(r=>r.on).ToList();
            Ready(grid,set,land,rules);
            string folder=Ground.Folder(grid.tiles[0]);
            int n=Points(grid,set), total=grid.tiles.Length;
            var chosen=Enumerable.Range(0,total).Where(i=>only==null || only.Contains(i)).ToList();
            var layers=rules.Select(r=>r.layer?r.layer:Ground.BuiltIn(folder,r.builtIn)).ToList();
            var memory=PaintMemory.Of(grid,true);
            var ready=new Dictionary<int,float[,,]>();
            var hand=new Dictionary<int,bool[]>();
            long kept=0;
            using var job=new ImportJob("ground textures",new ImportJob.Stage("Reading the ground","ground.read",chosen.Count*(double)n*n/1e6,.6),new ImportJob.Stage("Painting","ground.paint",chosen.Count*(double)n*n/1e6,.4));
            job.Begin("ground.read");
            for(int k=0;k<chosen.Count;k++)
            {
                job.Step((double)k/chosen.Count);
                ready[chosen[k]]=Weights(set,rules,land,Look(grid,set,chosen[k],n));
            }
            // Slopes are measured inside each tile, so neighbours meet halfway.
            Meet(grid,ready,n,rules.Count);
            // Hand work: blocks whose number is not the one left by the last painting.
            foreach(int t in chosen)
            {
                var data=grid.tiles[t].terrainData;
                var known=memory.tiles[t];
                if(!keepHandWork || known==null || known.blocks==null || known.resolution!=data.alphamapResolution || data.terrainLayers.Length==0) continue;
                var now=data.GetAlphamaps(0,0,known.resolution,known.resolution);
                var numbers=PaintMemory.Numbers(now,data.terrainLayers);
                if(numbers.Length!=known.blocks.Length) continue;
                var changed=new bool[numbers.Length];
                bool any=false;
                for(int i=0;i<numbers.Length;i++) any|=changed[i]=numbers[i]!=known.blocks[i];
                if(!any) continue;
                hand[t]=changed;
                // Its layers join the list, at the end.
                foreach(var layer in data.terrainLayers) if(layer && !layers.Contains(layer)) layers.Add(layer);
                ready[t]=Blend(ready[t],now,data.terrainLayers,layers,changed,ref kept);
            }
            // A layer nobody sees still costs a texture read for each pixel, and HDRP has room for eight.
            var used=new bool[layers.Count];
            foreach(var maps in ready.Values)
            {
                int depth=maps.GetLength(2);
                var sums=new double[depth];
                for(int v=0;v<n;v+=2) for(int u=0;u<n;u+=2) for(int i=0;i<depth;i++) sums[i]+=maps[v,u,i];
                for(int i=0;i<depth;i++) used[i]|=sums[i]>n*n*.25*.0005;
            }
            if(only!=null) for(int t=0;t<total;t++) if(!ready.ContainsKey(t))
                foreach(var layer in grid.tiles[t].terrainData.terrainLayers) { int at=layers.IndexOf(layer); if(at>=0) used[at]=true; }
            var list=Enumerable.Range(0,layers.Count).Where(i=>used[i]).ToArray();
            if(Ground.ShaderFits && list.Length>8) throw new InvalidDataException($"This paints {list.Length} textures and the terrain shader has room for 8. Turn some off, or join classes in one texture.");
            var final=list.Select(i=>layers[i]).ToArray();
            job.Begin("ground.paint");
            GridHistory.Record(grid,chosen.Select(i=>grid.tiles[i]),"Paint ground textures");
            for(int k=0;k<chosen.Count;k++)
            {
                job.Step((double)k/chosen.Count);
                int t=chosen[k]; var tile=grid.tiles[t]; var data=tile.terrainData; var maps=ready[t];
                int depth=maps.GetLength(2);
                var put=new float[n,n,final.Length];
                Parallel.For(0,n,v=>
                {
                    for(int u=0;u<n;u++)
                    {
                        float sum=0;
                        for(int i=0;i<list.Length;i++) if(list[i]<depth) sum+=maps[v,u,list[i]];
                        for(int i=0;i<list.Length;i++) put[v,u,i]=sum<=0?i==0?1:0:list[i]<depth?maps[v,u,list[i]]/sum:0;
                    }
                });
                data.terrainLayers=final;
                if(data.alphamapResolution!=n) data.alphamapResolution=n;
                data.SetAlphamaps(0,0,put);
                EditorUtility.SetDirty(data);
                ready[t]=null;
                // The numbers come from what the terrain really keeps. A block of hand work keeps saying so.
                var numbers=PaintMemory.Numbers(data.GetAlphamaps(0,0,n,n),final);
                if(hand.TryGetValue(t,out var mine) && mine.Length==numbers.Length) for(int i=0;i<numbers.Length;i++) if(mine[i]) numbers[i]=~numbers[i];
                memory.tiles[t]=new PaintMemory.Tile{resolution=n,blocks=numbers};
            }
            EditorUtility.SetDirty(memory);
            Dress(grid,set,rules,final);
            foreach(int t in chosen) AssetDatabase.SaveAssetIfDirty(grid.tiles[t].terrainData);
            AssetDatabase.SaveAssetIfDirty(memory);
            UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(grid.gameObject.scene);
            job.Finish();
            return (float)((double)kept/((double)chosen.Count*n*n));
        }

        /// <summary>The material for the painted layers. Changes of depth, repeat and relief need only this, no repaint.</summary>
        public static void Dress(TerrainGrid grid,GroundSet set) { Keep(set); Dress(grid,set,set.rules.Where(r=>r.on).ToList(),grid.tiles[0].terrainData.terrainLayers); }

        static void Dress(TerrainGrid grid,GroundSet set,List<GroundSet.Rule> rules,TerrainLayer[] layers)
        {
            string folder=Ground.Folder(grid.tiles[0]);
            var turn=new float[8]; var depth=new float[8];
            for(int i=0;i<8;i++)
            {
                turn[i]=1;
                if(i>=layers.Length) continue;
                var rule=rules.FirstOrDefault(r=>layers[i]==(r.layer?r.layer:Ground.BuiltIn(folder,r.builtIn)));
                if(rule==null) continue;
                turn[i]=rule.breakRepeat?rule.onTop?0:1:-1; depth[i]=rule.relief;   // rock keeps its strata level
            }
            var material=Ground.Look(folder,turn,depth,set.showRelief);
            if(material.HasProperty("_Picture"))
            {
                bool wanted=set.pictureFar>0 || set.pictureNear>0;
                var picture=wanted?Streaming.GridPicture(grid,folder):null;
                material.SetTexture("_Picture",picture);
                material.SetFloat("_PictureFar",picture?set.pictureFar:0); material.SetFloat("_PictureNear",picture?set.pictureNear:0);
                material.SetFloat("_PictureFrom",set.pictureFrom); material.SetFloat("_PictureTo",set.pictureTo);
            }
            foreach(var tile in grid.tiles)
            {
                tile.drawInstanced=true;
                tile.materialTemplate=material;
                EditorUtility.SetDirty(tile);
            }
            // Only now the grid has the material. Tiles of a split world open without the grid and read the place from the file.
            grid.PlacePicture(); EditorUtility.SetDirty(material); AssetDatabase.SaveAssetIfDirty(material);
        }

        static void Meet(TerrainGrid grid,Dictionary<int,float[,,]> all,int n,int depth)
        {
            // All the west-east borders first: the four tiles of a corner then end up with the same number.
            for(int pass=0;pass<2;pass++) for(int row=0;row<grid.rows;row++) for(int x=0;x<grid.columns;x++)
            {
                if(!all.TryGetValue(row*grid.columns+x,out var one)) continue;
                if(pass==0 && x+1<grid.columns && all.TryGetValue(row*grid.columns+x+1,out var east))
                    for(int k=0;k<n;k++) for(int i=0;i<depth;i++) one[k,n-1,i]=east[k,0,i]=(one[k,n-1,i]+east[k,0,i])/2;
                if(pass==1 && row+1<grid.rows && all.TryGetValue((row+1)*grid.columns+x,out var south))
                    for(int k=0;k<n;k++) for(int i=0;i<depth;i++) one[0,k,i]=south[n-1,k,i]=(one[0,k,i]+south[n-1,k,i])/2;
            }
        }

        static float[,,] Blend(float[,,] made,float[,,] now,TerrainLayer[] old,List<TerrainLayer> layers,bool[] changed,ref long kept)
        {
            int n=made.GetLength(0), m=now.GetLength(0), across=(m+PaintMemory.Block-1)/PaintMemory.Block;
            var all=new float[n,n,layers.Count];
            var to=old.Select(l=>layers.IndexOf(l)).ToArray();
            long mine=0;
            for(int v=0;v<n;v++) for(int u=0;u<n;u++)
            {
                int y=v*m/n, x=u*m/n;
                if(!changed[y/PaintMemory.Block*across+x/PaintMemory.Block]) { for(int i=0;i<made.GetLength(2);i++) all[v,u,i]=made[v,u,i]; continue; }
                for(int k=0;k<to.Length;k++) if(to[k]>=0) all[v,u,to[k]]+=now[y,x,k];
                mine++;
            }
            kept+=mine;
            return all;
        }

        public enum View { Picture, Classes, Result, Height, Slope }

        /// <summary>A small picture of one tile, without touching it. Result shows what Paint would do.</summary>
        public static Texture2D Preview(TerrainGrid grid,GroundSet set,int tile,int side,View view)
        {
            var picture=new Texture2D(side,side,TextureFormat.RGB24,false){hideFlags=HideFlags.HideAndDontSave,wrapMode=TextureWrapMode.Clamp};
            var pixels=new Color32[side*side];
            var data=grid.tiles[tile].terrainData;
            var land=LandMap.Of(grid);
            if(view==View.Picture && !Ground.PictureOf(grid.tiles[tile])) view=View.Height;
            if(view==View.Classes && !land) view=View.Picture;
            if(view==View.Picture)
            {
                var plain=ScriptableObject.CreateInstance<GroundSet>();
                try { pixels=Colours(grid,plain,tile,side); } finally { UnityEngine.Object.DestroyImmediate(plain); }
            }
            else if(view==View.Classes)
            {
                var colours=new Color32[256];
                foreach(var c in land.classes) colours[c.id]=c.color;
                for(int y=0;y<side;y++) for(int x=0;x<side;x++) pixels[y*side+x]=colours[land.At(tile,x*(land.resolution-1)/(side-1),y*(land.resolution-1)/(side-1))];
            }
            else if(view==View.Result)
            {
                var rules=set.rules.Where(r=>r.on).ToList();
                Ready(grid,set,land,rules);
                var maps=Weights(set,rules,land,Look(grid,set,tile,side));
                for(int y=0;y<side;y++) for(int x=0;x<side;x++)
                {
                    var sum=Color.clear;
                    for(int i=0;i<rules.Count;i++) sum+=rules[i].colour*maps[y,x,i];
                    pixels[y*side+x]=sum;
                }
            }
            else
            {
                float low=float.MaxValue, high=float.MinValue;
                foreach(var t in grid.tiles) { low=Mathf.Min(low,t.transform.position.y+t.terrainData.bounds.min.y); high=Mathf.Max(high,t.transform.position.y+t.terrainData.bounds.max.y); }
                float at=grid.tiles[tile].transform.position.y;
                for(int y=0;y<side;y++) for(int x=0;x<side;x++)
                {
                    float u=(float)x/(side-1), v=(float)y/(side-1), s=data.GetSteepness(u,v);
                    float share=view==View.Slope?s/60:Mathf.InverseLerp(low,high,at+data.GetInterpolatedHeight(u,v));
                    pixels[y*side+x]=view==View.Slope?Color.Lerp(new Color(.12f,.35f,.2f),new Color(.95f,.35f,.15f),share):Color.Lerp(new Color(.08f,.12f,.2f),Color.white,share)*(1-.5f*Mathf.Clamp01(s/60));
                }
            }
            picture.SetPixels32(pixels); picture.Apply();
            return picture;
        }
    }
}
