using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace YmirLand.Editor
{
    /// <summary>The light meshes of the tiles of a world, all with one picture, so the horizon costs little. Some of them can be
    /// made again alone: then the others stay, and their heights are read only where they touch.</summary>
    sealed class Horizon
    {
        readonly string folder; readonly int columns, rows, n; readonly float size; readonly WorldFile file; readonly bool all;
        readonly SortedSet<int> due=new SortedSet<int>(); readonly MapPicture picture;
        readonly Dictionary<int,(float[,] height,float error)> known=new Dictionary<int,(float[,],float)>();

        public Horizon(string folder,int columns,int rows,float size,WorldFile file,Streaming.Options options,bool all,int samples)
        {
            this.folder=folder; this.columns=columns; this.rows=rows; this.size=size; this.file=file;
            int count=columns*rows, wanted=options.farDetail>0?Mathf.ClosestPowerOfTwo(options.farDetail):count<=64?64:32;
            n=all || file.quads==0?Mathf.Min(wanted,samples>1?samples-1:wanted):file.quads;
            file.quads=n; StreamedWorld.Save(file); this.all=all || !File.Exists(folder+"/Horizon.png");
            picture=this.all?new MapPicture(columns,rows,options.farPicture):new MapPicture(columns,rows,folder+"/Horizon.png");
        }

        public void Add(int tile,Terrain terrain) { due.Add(tile); known[tile]=Light(terrain.terrainData); picture.Put(tile,terrain); }

        /// <summary>Only the border of this tile changed, with the ground beside it: a new mesh, and the picture stays.</summary>
        public void Follow(int tile) => due.Add(tile);

        /// <summary>A few of the heights in metres, and how far the light border strays from the real one, to close the gap between them.</summary>
        (float[,],float) Light(TerrainData data)
        {
            int resolution=Mathf.Max(data.heightmapResolution,n+1), step=(resolution-1)/n; float error=0;
            var full=TileSamples.Read(data,resolution); var height=new float[n+1,n+1];
            for(int v=0;v<=n;v++) for(int u=0;u<=n;u++) height[v,u]=full[v*step,u*step]*data.size.y;
            for(int k=0;k<resolution-1;k++)
            {
                int a=k/step; float f=(k%step)/(float)step;
                void Side(float real,float from,float to) => error=Mathf.Max(error,Mathf.Abs(real-Mathf.Lerp(from,to,f))*data.size.y);
                Side(full[0,k],full[0,a*step],full[0,(a+1)*step]); Side(full[resolution-1,k],full[resolution-1,a*step],full[resolution-1,(a+1)*step]);
                Side(full[k,0],full[a*step,0],full[(a+1)*step,0]); Side(full[k,resolution-1],full[a*step,resolution-1],full[(a+1)*step,resolution-1]);
            }
            return (height,error);
        }

        (float[,] height,float error) Of(int tile)
        {
            if(known.TryGetValue(tile,out var light)) return light;
            string path=AssetDatabase.GUIDToAssetPath(file.ground[tile]); bool loaded=AssetDatabase.IsMainAssetAtPathLoaded(path);
            var data=AssetDatabase.LoadAssetAtPath<TerrainData>(path);
            if(!data) throw new InvalidDataException("The terrain data of a tile is missing: "+path);
            known[tile]=light=Light(data);
            if(!loaded) Resources.UnloadAsset(data);
            return light;
        }

        /// <summary>Saves the meshes of the added tiles, by their number, and the picture. Cancelled, it leaves the files as they were.</summary>
        public Dictionary<int,Mesh> Finish(out Material material)
        {
            string path=folder+"/Horizon.asset"; CityMeshes container=null; int wide=columns*n+1, deep=rows*n+1; float cell=size/n;
            var made=new Dictionary<int,Mesh>(); int done=0;
            foreach(int i in due)
            {
                ImportJob.Tell("horizon",.7*done++/due.Count);
                int x=i%columns, z=rows-1-i/columns; var mine=Of(i);
                float Height(int gx,int gz)
                {   // Inside this tile, or in the one beside it.
                    int cx=gx<x*n?x-1:gx>(x+1)*n?x+1:x, cz=gz<z*n?z-1:gz>(z+1)*n?z+1:z;
                    return (cx==x && cz==z?mine:Of((rows-1-cz)*columns+cx)).height[gz-cz*n,gx-cx*n];
                }
                var points=new List<Vector3>(); var normals=new List<Vector3>(); var uv=new List<Vector2>(); var triangles=new List<int>();
                void Point(int u,int v,float down)
                {
                    int gx=x*n+u, gz=z*n+v, w=Mathf.Max(0,gx-1), e=Mathf.Min(wide-1,gx+1), s=Mathf.Max(0,gz-1), t=Mathf.Min(deep-1,gz+1);
                    points.Add(new Vector3(u*cell,mine.height[v,u]-down,v*cell));
                    normals.Add(new Vector3((Height(w,gz)-Height(e,gz))/((e-w)*cell),1,(Height(gx,s)-Height(gx,t))/((t-s)*cell)).normalized);
                    uv.Add(new Vector2(gx/(float)(wide-1),gz/(float)(deep-1)));
                }
                for(int v=0;v<=n;v++) for(int u=0;u<=n;u++) Point(u,v,0);
                for(int v=0;v<n;v++) for(int u=0;u<n;u++)
                {
                    int a=v*(n+1)+u, b=a+n+1;
                    triangles.AddRange(new[]{a,b,b+1,a,b+1,a+1});
                }
                float skirt=mine.error*1.5f+cell*.1f;
                void Skirt(Func<int,(int u,int v)> at)
                {
                    int first=points.Count;
                    for(int k=0;k<=n;k++) { var (u,v)=at(k); Point(u,v,skirt); }
                    for(int k=0;k<n;k++)
                    {
                        var (u,v)=at(k); var (p,q)=at(k+1);
                        int a=v*(n+1)+u, b=q*(n+1)+p;
                        triangles.AddRange(new[]{a,b,first+k+1,a,first+k+1,first+k});
                    }
                }
                Skirt(k=>(k,0)); Skirt(k=>(n,k)); Skirt(k=>(n-k,n)); Skirt(k=>(0,n-k));
                var mesh=new Mesh { name=$"Far_{x}_{i/columns}" };
                mesh.SetVertices(points); mesh.SetNormals(normals); mesh.SetUVs(0,uv); mesh.SetTriangles(triangles,0);
                mesh.UploadMeshData(true);   // no second copy in memory for scripts
                made[i]=mesh;
            }
            if(!all) container=AssetDatabase.LoadAssetAtPath<CityMeshes>(path);
            bool fresh=!container;
            if(fresh)
            {
                AssetDatabase.DeleteAsset(path);
                AssetDatabase.CreateAsset(container=ScriptableObject.CreateInstance<CityMeshes>(),path);
            }
            var old=fresh?Array.Empty<UnityEngine.Object>():AssetDatabase.LoadAllAssetsAtPath(path);
            foreach(var mesh in made.Values)
            {
                foreach(var before in old.OfType<Mesh>().Where(m=>m && m.name==mesh.name)) UnityEngine.Object.DestroyImmediate(before,true);
                AssetDatabase.AddObjectToAsset(mesh,container);
            }
            var map=picture.Save(folder+"/Horizon.png");
            material=old.OfType<Material>().FirstOrDefault(m=>m);
            if(!material) AssetDatabase.AddObjectToAsset(material=Look(map),container);
            EditorUtility.SetDirty(container); AssetDatabase.SaveAssetIfDirty(container);
            return made;
        }

        static Material Look(Texture2D picture)
        {
            var pipeline=GraphicsSettings.currentRenderPipeline;
            var material=new Material(pipeline?pipeline.defaultMaterial:AssetDatabase.GetBuiltinExtraResource<Material>("Default-Material.mat")) { name="Horizon" };
            foreach(string name in new[]{"_BaseMap","_BaseColorMap","_MainTex"}) if(material.HasProperty(name)) material.SetTexture(name,picture);
            foreach(string name in new[]{"_BaseColor","_Color"}) if(material.HasProperty(name)) material.SetColor(name,Color.white);
            foreach(string name in new[]{"_Smoothness","_Glossiness","_Metallic"}) if(material.HasProperty(name)) material.SetFloat(name,0);
            return material;
        }
    }

    /// <summary>The pictures of the tiles in one. A tile without a picture gets the mean colours of its layers.</summary>
    sealed class MapPicture
    {
        readonly int columns, rows, part; readonly Texture2D all; readonly Dictionary<Texture,Color> means=new Dictionary<Texture,Color>();

        public MapPicture(int columns,int rows,int side)
        {
            this.columns=columns; this.rows=rows;
            part=Mathf.Max(8,Mathf.ClosestPowerOfTwo(side)/Mathf.NextPowerOfTwo(Mathf.Max(columns,rows)));
            all=new Texture2D(part*columns,part*rows,TextureFormat.RGB24,false);
        }

        /// <summary>Goes on from a picture that was saved.</summary>
        public MapPicture(int columns,int rows,string path)
        {
            this.columns=columns; this.rows=rows;
            all=new Texture2D(2,2,TextureFormat.RGB24,false); all.LoadImage(File.ReadAllBytes(path)); part=all.width/columns;
        }

        public void Put(int tile,Terrain terrain)
        {
            int x=tile%columns*part, y=(rows-1-tile/columns)*part; var layer=Ground.PictureOf(terrain);
            if(layer && layer.diffuseTexture)
            {
                var before=RenderTexture.active; var target=RenderTexture.GetTemporary(part,part,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
                Graphics.Blit(layer.diffuseTexture,target);
                RenderTexture.active=target;
                all.ReadPixels(new Rect(0,0,part,part),x,y,false);
                RenderTexture.active=before; RenderTexture.ReleaseTemporary(target);
                return;
            }
            var data=terrain.terrainData; var layers=data.terrainLayers;
            var colours=layers.Select(l=>l && l.diffuseTexture?Mean(l.diffuseTexture)*(Color)l.diffuseRemapMax:Color.grey).ToArray();
            if(layers.Length==0) colours=new[]{Color.grey};
            int m=data.alphamapResolution;
            var maps=layers.Length>0?data.GetAlphamaps(0,0,m,m):null;
            for(int v=0;v<part;v++) for(int u=0;u<part;u++)
            {
                var c=Color.clear;
                if(maps==null) c=colours[0];
                else for(int k=0;k<colours.Length;k++) c+=colours[k]*maps[v*m/part,u*m/part,k];
                all.SetPixel(x+u,y+v,c);
            }
        }

        public Texture2D Save(string path)
        {
            File.WriteAllBytes(path,all.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(all);
            AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
            var importer=(TextureImporter)AssetImporter.GetAtPath(path);
            if(importer.wrapMode!=TextureWrapMode.Clamp || importer.maxTextureSize!=8192)
            {
                importer.wrapMode=TextureWrapMode.Clamp; importer.maxTextureSize=8192; importer.anisoLevel=4; importer.alphaSource=TextureImporterAlphaSource.None;
                importer.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        }

        Color Mean(Texture2D picture)
        {
            if(means.TryGetValue(picture,out var mean)) return mean;
            var one=RenderTexture.GetTemporary(8,8,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
            var before=RenderTexture.active;
            Graphics.Blit(picture,one);
            RenderTexture.active=one;
            var read=new Texture2D(8,8,TextureFormat.RGB24,false);
            read.ReadPixels(new Rect(0,0,8,8),0,0,false);
            RenderTexture.active=before;
            RenderTexture.ReleaseTemporary(one);
            mean=Color.clear;
            foreach(var c in read.GetPixels()) mean+=c/64;
            UnityEngine.Object.DestroyImmediate(read);
            return means[picture]=mean;
        }
    }
}
