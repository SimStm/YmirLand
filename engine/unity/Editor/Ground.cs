using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace YmirLand.Editor
{
    /// <summary>Close-up ground instead of the picture of the terrain: tiled textures chosen from its colours and slopes.</summary>
    public static class Ground
    {
        public enum Kind { Landscape, Town }

        sealed class Soil
        {
            public string file; public float size, turn=1, relief=.02f; public Color like, tint=Color.white;
            public Soil(string file,float size,float r,float g,float b) { this.file=file; this.size=size; like=new Color(r,g,b); }
        }
        // like: the colour in the picture that asks for this layer. Rock has none, slopes ask for it.
        // relief: depth in meters, for whoever turns Show Relief on in the material.
        static readonly Soil Grass=new Soil("grass",5,.28f,.33f,.21f), Dry=new Soil("grass_dry",6,.6f,.54f,.4f), Earth=new Soil("soil",4,.42f,.33f,.25f){relief=.03f},
            Scree=new Soil("scree",8,.48f,.49f,.5f){relief=.08f}, Snow=new Soil("snow",10,.92f,.94f,.96f){relief=.03f}, Rock=new Soil("rock",16,0,0,0){turn=0,relief=.12f}, Concrete=new Soil("concrete",4,0,0,0){tint=new Color(.55f,.58f,.62f),relief=.01f};
        const string Menus="Tools/YmirLand/Ground Textures/";
        static string Textures => Places.Package+"Ground/";

        [MenuItem(Menus+"Landscape",false,60)] static void Landscape() => Selected(g=>Dress(g,Kind.Landscape));
        [MenuItem(Menus+"Town",false,61)] static void Town() => Selected(g=>Dress(g,Kind.Town));
        [MenuItem(Menus+"Back to the Picture",false,80)] static void Picture() => Selected(Restore);

        static void Selected(Action<TerrainGrid> action)
        {
            var grid=Selection.activeGameObject ? Selection.activeGameObject.GetComponentInParent<TerrainGrid>() : null;
            try
            {
                if(!grid) throw new InvalidDataException("Select a terrain imported from YmirLand.");
                action(grid);
            }
            catch(Exception e) { EditorUtility.DisplayDialog("YmirLand",e.Message,"OK"); if(!(e is InvalidDataException)) Debug.LogException(e); }
            finally { EditorUtility.ClearProgressBar(); }
        }

        /// <summary>The shader has versions for URP and HDRP 17 or later (Unity 6) and for the Built-in pipeline.</summary>
        public static bool ShaderFits
        {
            get
            {
                if(!Shader.Find("Ymir/Terrain")) return false;
                var pipeline=GraphicsSettings.currentRenderPipeline;
                if(!pipeline) return true;
                var package=UnityEditor.PackageManager.PackageInfo.FindForAssembly(pipeline.GetType().Assembly);
                return package!=null && int.TryParse(package.version.Split('.')[0],out int major) && major>=17;
            }
        }

        internal static string Folder(Terrain tile) => Path.GetDirectoryName(AssetDatabase.GetAssetPath(tile.terrainData)).Replace('\\','/');
        internal static TerrainLayer PictureOf(Terrain tile)
        {
            string name=Path.GetFileNameWithoutExtension(AssetDatabase.GetAssetPath(tile.terrainData)).Replace("Terrain_","Layer_");
            return AssetDatabase.LoadAssetAtPath<TerrainLayer>(Folder(tile)+"/"+name+".terrainlayer");
        }

        static void Ready(TerrainGrid grid)
        {
            if(CityImporter.ArcadeShapes(grid)) throw new InvalidDataException("The roads already shaped and painted this terrain. Undo or delete them, change the ground, then import the roads again.");
            foreach(var tile in grid.tiles)
            {
                var picture=PictureOf(tile);
                if(!picture || !picture.diffuseTexture) throw new InvalidDataException("The picture of "+tile.name+" is missing. Import the terrain again.");
                foreach(var layer in tile.terrainData.terrainLayers)
                    if(layer!=picture && !AssetDatabase.GetAssetPath(layer).StartsWith(Folder(tile)+"/Ground_"))
                        throw new InvalidDataException(tile.name+" has layers of your own, which this would replace. Remove them first.");
            }
        }

        public static void Restore(TerrainGrid grid)
        {
            Ready(grid);
            foreach(var tile in grid.tiles)
            {
                var data=tile.terrainData;
                data.terrainLayers=new[]{PictureOf(tile)};
                data.alphamapResolution=32;
                var all=new float[32,32,1];
                for(int v=0;v<32;v++) for(int u=0;u<32;u++) all[v,u,0]=1;
                data.SetAlphamaps(0,0,all);
                tile.materialTemplate=PipelineMaterial();
                EditorUtility.SetDirty(data); EditorUtility.SetDirty(tile);
            }
            AssetDatabase.SaveAssets();
            UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(grid.gameObject.scene);
        }

        static Material PipelineMaterial()
        {
            var pipeline=GraphicsSettings.currentRenderPipeline;
            return pipeline ? pipeline.defaultTerrainMaterial : AssetDatabase.GetBuiltinExtraResource<Material>("Default-Terrain-Standard.mat");
        }

        static TerrainLayer Layer(string folder,Soil soil)
        {
            string path=folder+"/Ground_"+soil.file+".terrainlayer";
            var layer=AssetDatabase.LoadAssetAtPath<TerrainLayer>(path);
            if(layer) return layer;
            Texture2D Map(string name) => AssetDatabase.LoadAssetAtPath<Texture2D>(Textures+soil.file+"_"+name) ?? throw new InvalidDataException("Missing texture in the package: "+soil.file+"_"+name);
            layer=new TerrainLayer { diffuseTexture=Map("color.jpg"), normalMapTexture=Map("normal.jpg"), maskMapTexture=Map("mask.png"),
                tileSize=Vector2.one*soil.size, maskMapRemapMax=new Vector4(1,1,1,.8f), diffuseRemapMax=soil.tint, smoothness=0 };
            AssetDatabase.CreateAsset(layer,path);
            return layer;
        }

        static readonly Soil Sand=new Soil("sand",7,.84f,.76f,.64f), Forest=new Soil("forest",4,.32f,.24f,.18f){relief=.03f};
        static readonly Soil[] All={Grass,Dry,Earth,Scree,Snow,Rock,Concrete,Sand,Forest};
        internal static string[] BuiltIns => Array.ConvertAll(All,s=>s.file);

        /// <summary>The Terrain Layer of a texture of the package, made beside the terrain on first use.</summary>
        internal static TerrainLayer BuiltIn(string folder,string file) =>
            Layer(folder,Array.Find(All,s=>s.file==file) ?? throw new InvalidDataException("Choose a layer, or a texture of the package, for each rule that is on."));

        /// <summary>The material of a dressed terrain: turn, relief in meters for each of its eight layers. The terrain
        /// material of the pipeline where the shader does not run.</summary>
        internal static Material Look(string folder,float[] turn,float[] relief,bool show)
        {
            if(!ShaderFits)
            {
                Debug.LogWarning("YmirLand: the terrain shader needs URP or HDRP 17 or later. The textures use the terrain shader of this pipeline, and their repeat shows.");
                return PipelineMaterial();
            }
            string path=folder+"/Ground.mat";
            var material=AssetDatabase.LoadAssetAtPath<Material>(path);
            if(!material) AssetDatabase.CreateAsset(material=new Material(Shader.Find("Ymir/Terrain")),path);
            material.SetVector("_TurnA",new Vector4(turn[0],turn[1],turn[2],turn[3])); material.SetVector("_TurnB",new Vector4(turn[4],turn[5],turn[6],turn[7]));
            material.SetVector("_ReliefA",new Vector4(relief[0],relief[1],relief[2],relief[3])); material.SetVector("_ReliefB",new Vector4(relief[4],relief[5],relief[6],relief[7]));
            material.SetFloat("_UseRelief",show?1:0);
            if(show) material.EnableKeyword("_RELIEF"); else material.DisableKeyword("_RELIEF");
            EditorUtility.SetDirty(material);
            AssetDatabase.SaveAssetIfDirty(material);
            return material;
        }

        public static void Dress(TerrainGrid grid,Kind kind)
        {
            Ready(grid);
            var soils=kind==Kind.Town ? new[]{Concrete,Grass} : new[]{Grass,Dry,Earth,Scree,Snow,Rock};
            string folder=Folder(grid.tiles[0]);
            var painted=new List<float[,,]>();
            var used=new bool[soils.Length];
            for(int t=0;t<grid.tiles.Length;t++)
            {
                if(!Application.isBatchMode && EditorUtility.DisplayCancelableProgressBar("YmirLand","Ground "+grid.tiles[t].name,(float)t/grid.tiles.Length))
                    throw new InvalidDataException("Cancelled. Nothing changed.");
                painted.Add(Paint(grid.tiles[t],soils,kind,used));
            }
            // Slopes are measured inside each tile, so neighbours meet halfway.
            void Meet(float[,,] one,float[,,] other,bool side)
            {
                int n=one.GetLength(0);
                for(int k=0;k<n;k++) for(int i=0;i<soils.Length;i++)
                    if(side) one[k,n-1,i]=other[k,0,i]=(one[k,n-1,i]+other[k,0,i])/2;
                    else one[0,k,i]=other[n-1,k,i]=(one[0,k,i]+other[n-1,k,i])/2;
            }
            for(int row=0;row<grid.rows;row++) for(int x=0;x+1<grid.columns;x++) Meet(painted[row*grid.columns+x],painted[row*grid.columns+x+1],true);
            for(int row=0;row+1<grid.rows;row++) for(int x=0;x<grid.columns;x++) Meet(painted[row*grid.columns+x],painted[(row+1)*grid.columns+x],false);
            // A layer nobody sees still costs a texture read per pixel, and HDRP has room for eight.
            var keep=new List<int>();
            for(int i=0;i<soils.Length;i++) if(used[i]) keep.Add(i);
            var layers=keep.ConvertAll(i=>Layer(folder,soils[i])).ToArray();
            Material material=null;
            if(ShaderFits)
            {
                string path=folder+"/Ground.mat";
                material=AssetDatabase.LoadAssetAtPath<Material>(path);
                if(!material) AssetDatabase.CreateAsset(material=new Material(Shader.Find("Ymir/Terrain")),path);
                Vector4 a=Vector4.one, b=Vector4.one, deepA=Vector4.zero, deepB=Vector4.zero;
                for(int i=0;i<keep.Count;i++)
                    if(i<4) { a[i]=soils[keep[i]].turn; deepA[i]=soils[keep[i]].relief; }
                    else { b[i-4]=soils[keep[i]].turn; deepB[i-4]=soils[keep[i]].relief; }
                material.SetVector("_TurnA",a); material.SetVector("_TurnB",b);
                material.SetVector("_ReliefA",deepA); material.SetVector("_ReliefB",deepB);
                EditorUtility.SetDirty(material);
            }
            else Debug.LogWarning("YmirLand: the terrain shader needs URP or HDRP 17 or later. The textures use the terrain shader of this pipeline, and their repeat shows.");
            for(int t=0;t<grid.tiles.Length;t++)
            {
                var tile=grid.tiles[t]; var data=tile.terrainData; var all=painted[t]; int n=all.GetLength(0);
                data.terrainLayers=layers;
                data.alphamapResolution=n;
                var map=new float[n,n,keep.Count];
                for(int v=0;v<n;v++) for(int u=0;u<n;u++)
                {
                    float sum=0;
                    foreach(int i in keep) sum+=all[v,u,i];
                    for(int k=0;k<keep.Count;k++) map[v,u,k]=sum>0 ? all[v,u,keep[k]]/sum : k==0 ? 1 : 0;
                }
                data.SetAlphamaps(0,0,map);
                tile.drawInstanced=true;
                tile.materialTemplate=material ? material : PipelineMaterial();
                EditorUtility.SetDirty(data); EditorUtility.SetDirty(tile);
            }
            AssetDatabase.SaveAssets();
            UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(grid.gameObject.scene);
        }

        /// <summary>The picture before compression. Terrains imported by an older package keep it readable, without a file.</summary>
        static Color32[] Pixels(Texture2D picture)
        {
            if(picture.isReadable) return picture.GetPixels32();
            var full=new Texture2D(2,2,TextureFormat.RGB24,false);
            try
            {
                if(!full.LoadImage(File.ReadAllBytes(AssetDatabase.GetAssetPath(picture))) || full.width!=picture.width) throw new InvalidDataException("Could not read "+picture.name+".");
                return full.GetPixels32();
            }
            finally { UnityEngine.Object.DestroyImmediate(full); }
        }

        static float[,,] Paint(Terrain tile,Soil[] soils,Kind kind,bool[] used)
        {
            var data=tile.terrainData; var picture=(Texture2D)PictureOf(tile).diffuseTexture;
            int n=Mathf.Clamp(Mathf.NextPowerOfTwo(Mathf.CeilToInt(data.size.x)),64,512), m=picture.width;
            var pixels=Pixels(picture);
            // Sums of the picture, so the mean of any box costs four reads.
            var sums=new double[(m+1)*(m+1),3];
            for(int y=0;y<m;y++)
            {
                double r=0,g=0,b=0;
                for(int x=0;x<m;x++)
                {
                    var c=pixels[y*m+x]; r+=c.r; g+=c.g; b+=c.b; int at=(y+1)*(m+1)+x+1;
                    sums[at,0]=sums[at-m-1,0]+r; sums[at,1]=sums[at-m-1,1]+g; sums[at,2]=sums[at-m-1,2]+b;
                }
            }
            var map=new float[n,n,soils.Length]; var w=new float[soils.Length]; var total=new double[soils.Length];
            int half=Mathf.Max(1,Mathf.CeilToInt(m*1.5f/data.size.x)), wide=Mathf.Max(1,Mathf.CeilToInt(m*15f/data.size.x)), rock=Array.IndexOf(soils,Rock), snow=Array.IndexOf(soils,Snow), grass=Array.IndexOf(soils,Grass);
            for(int v=0;v<n;v++) for(int u=0;u<n;u++)
            {
                // The first and last column lie on the border, as in the shader, so neighbouring tiles agree there.
                float px=(float)u/(n-1), py=(float)v/(n-1);
                int cx=Mathf.RoundToInt(px*(m-1)), cy=Mathf.RoundToInt(py*(m-1));
                // The box shrinks towards a border, down to the pixels both tiles share.
                float Mean(int c,int reach)
                {
                    int hx=Mathf.Min(reach,Mathf.Min(cx,m-1-cx)), hy=Mathf.Min(reach,Mathf.Min(cy,m-1-cy)), x0=cx-hx, x1=cx+hx+1, y0=cy-hy, y1=cy+hy+1;
                    return (float)((sums[y1*(m+1)+x1,c]-sums[y0*(m+1)+x1,c]-sums[y1*(m+1)+x0,c]+sums[y0*(m+1)+x0,c])/(255.0*(x1-x0)*(y1-y0)));
                }
                float r=Mean(0,half), g=Mean(1,half), b=Mean(2,half), sum=0;
                if(kind==Kind.Town)
                {
                    // Roofs, streets and yards look alike from above: only plants are told apart.
                    float green=(g-(r+b)/2)/Mathf.Max(.08f,Mathf.Max(g,Mathf.Max(r,b)));
                    w[grass]=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.03f,.08f,green)); w[1-grass]=1-w[grass]; sum=1;
                }
                else
                {
                    float steep=Mathf.SmoothStep(0,1,Mathf.InverseLerp(33,44,data.GetSteepness(px,py)));
                    float light=(r+g+b)/3, dark=Mathf.Max(.1f,light);
                    // Snow covers a wide place: a white roof is not snow.
                    float white=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.62f,.75f,(Mean(0,wide)+Mean(1,wide)+Mean(2,wide))/3));
                    for(int i=0;i<soils.Length;i++)
                    {
                        if(i==rock) continue;
                        var s=soils[i].like; float other=(s.r+s.g+s.b)/3, d=light-other;
                        // The hue is compared at equal light, or a wood in the shade would pass for grey stone.
                        float dr=(r-light)/dark-(s.r/other-1), dg=(g-light)/dark-(s.g/other-1), db=(b-light)/dark-(s.b/other-1);
                        sum+=w[i]=(Mathf.Exp(-(dr*dr+dg*dg+db*db+d*d*.4f)/.012f)+1e-6f)*(i==snow ? white : 1);
                    }
                    for(int i=0;i<soils.Length;i++) w[i]=i==rock ? steep : w[i]/sum*(1-steep);
                }
                for(int i=0;i<soils.Length;i++) { map[v,u,i]=w[i]; total[i]+=w[i]; }
            }
            for(int i=0;i<soils.Length;i++) if(total[i]>n*n*.002) used[i]=true;
            return map;
        }
    }
}
