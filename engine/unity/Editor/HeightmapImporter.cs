using System;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>Heights from a file of any program, and a grid made from them.</summary>
    public static class HeightmapImporter
    {
        [Serializable]
        public sealed class Options
        {
            [Tooltip("Width of the area in meters, from west to east.")] public float width=4096;
            [Tooltip("Height in meters of a black pixel. Ignored for EXR and TIFF files with real heights.")] public float lowest=0;
            [Tooltip("Height in meters of a white pixel. Ignored for EXR and TIFF files with real heights.")] public float highest=600;
            [Tooltip("The file holds heights in meters, as the EXR and 32-bit TIFF files of YmirLand.")] public bool meters;
            [Tooltip("Tiles from west to east. The others follow from the shape of the picture. Tiles of 1 to 2 km suit driving.")] public int tiles=2;
            [Tooltip("Samples a side of each tile. Automatic keeps the detail of the file.")] public int samples=0;
            [Tooltip("RAW files only: bytes from high to low, as some programs for Mac write them.")] public bool bigEndian;
            [Tooltip("RAW files only: the first row is the south one.")] public bool southFirst;
            [Tooltip("Picture to lay over the ground. Empty paints it by height and slope.")] public string picture="";
        }

        /// <summary>Rows from south to north. From 0 to 1, or in meters when the file says so.</summary>
        public static float[,] Read(string path,bool bigEndian=false,bool southFirst=false)
        {
            string kind=Path.GetExtension(path).ToLowerInvariant();
            if(kind==".r16" || kind==".raw")
            {
                var bytes=File.ReadAllBytes(path);
                int n=(int)Math.Round(Math.Sqrt(bytes.Length/2.0));
                if((long)n*n*2!=bytes.Length || n<2) throw new InvalidDataException("A RAW heightmap has to be square, with 16 bits for each sample and nothing else in the file.");
                var all=new float[n,n];
                for(int y=0;y<n;y++) for(int x=0;x<n;x++)
                {
                    int at=(y*n+x)*2, code=bigEndian?bytes[at]<<8|bytes[at+1]:bytes[at]|bytes[at+1]<<8;
                    all[southFirst?y:n-1-y,x]=code/65535f;
                }
                return all;
            }
            if(Array.IndexOf(new[]{".png",".tif",".tiff",".exr"},kind)<0) throw new InvalidDataException("Choose a RAW, R16, PNG, TIFF or EXR file.");
            // The importer of Unity reads the others, at full depth. The copy lives in the project only while it is read.
            string copy=AssetDatabase.GenerateUniqueAssetPath("Assets/YmirLand heightmap"+kind);
            try
            {
                File.Copy(path,copy);
                AssetDatabase.ImportAsset(copy,ImportAssetOptions.ForceSynchronousImport);
                if(!(AssetImporter.GetAtPath(copy) is TextureImporter importer)) throw new InvalidDataException("Unity could not read this picture.");
                importer.sRGBTexture=false; importer.isReadable=true; importer.mipmapEnabled=false; importer.npotScale=TextureImporterNPOTScale.None;
                importer.maxTextureSize=16384; importer.alphaSource=TextureImporterAlphaSource.None;
                var settings=importer.GetDefaultPlatformTextureSettings();
                settings.format=TextureImporterFormat.RGBAFloat; settings.textureCompression=TextureImporterCompression.Uncompressed; settings.maxTextureSize=16384;
                importer.SetPlatformTextureSettings(settings);
                importer.SaveAndReimport();
                var texture=AssetDatabase.LoadAssetAtPath<Texture2D>(copy);
                if(!texture) throw new InvalidDataException("Unity could not read this picture.");
                int w=texture.width, h=texture.height;
                var pixels=texture.GetPixelData<Color>(0);
                var all=new float[h,w];
                for(int y=0;y<h;y++) for(int x=0;x<w;x++) all[y,x]=pixels[y*w+x].r;
                return all;
            }
            finally { AssetDatabase.DeleteAsset(copy); }
        }

        /// <summary>The heights in meters.</summary>
        public static float[,] Meters(float[,] values,Options o)
        {
            if(o.meters) return values;
            if(o.highest<=o.lowest) throw new InvalidDataException("The highest point has to be above the lowest.");
            int h=values.GetLength(0), w=values.GetLength(1);
            for(int y=0;y<h;y++) for(int x=0;x<w;x++) values[y,x]=o.lowest+values[y,x]*(o.highest-o.lowest);
            return values;
        }

        /// <summary>Writes the tiles as YmirLand exports them and imports that, so both ways give the same kind of grid.</summary>
        public static TerrainGrid Import(string path,Options o)
        {
            if(o.width<=0 || o.tiles<1 || o.tiles>16) throw new InvalidDataException("Choose a width above 0 and 1 to 16 tiles.");
            var values=Meters(Read(path,o.bigEndian,o.southFirst),o);
            int h=values.GetLength(0), w=values.GetLength(1), rows=Mathf.Clamp(Mathf.RoundToInt(o.tiles*(h-1f)/(w-1)),1,16);
            int n=o.samples>0?o.samples:Mathf.Clamp(Mathf.ClosestPowerOfTwo(Mathf.Max(1,(w-1)/o.tiles)),32,4096)+1;
            if(n<33 || n>4097 || !Mathf.IsPowerOfTwo(n-1)) throw new InvalidDataException("A tile has 33 to 4097 samples a side: a power of two, plus one.");
            float low=float.MaxValue, high=float.MinValue, size=o.width/o.tiles;
            foreach(float v in values) { if(float.IsNaN(v) || float.IsInfinity(v)) throw new InvalidDataException("The file has places without a height."); low=Mathf.Min(low,v); high=Mathf.Max(high,v); }
            float tall=Mathf.Max(1,high-low);
            string home=Path.GetFullPath("Temp/YmirLandHeightmap"), folder=home+"/tiles";
            if(Directory.Exists(home)) Directory.Delete(home,true);
            Directory.CreateDirectory(folder);
            Texture2D cover=null;
            try
            {
                if(!string.IsNullOrEmpty(o.picture))
                {
                    cover=new Texture2D(2,2,TextureFormat.RGB24,false);
                    if(!cover.LoadImage(File.ReadAllBytes(o.picture))) throw new InvalidDataException("The picture has to be a PNG or JPEG file.");
                }
                int m=cover?Mathf.Clamp(Mathf.ClosestPowerOfTwo(cover.width/o.tiles),32,4096):Mathf.Min(n-1,512);
                for(int row=0;row<rows;row++) for(int x=0;x<o.tiles;x++)
                {
                    EditorUtility.DisplayProgressBar("YmirLand",$"Cutting tile {x}, {row}",(float)(row*o.tiles+x)/(rows*o.tiles));
                    double fx=(w-1.0)/(o.tiles*(n-1)), fy=(h-1.0)/(rows*(n-1));
                    var bytes=new byte[n*n*2];
                    System.Threading.Tasks.Parallel.For(0,n,y=>
                    {
                        for(int u=0;u<n;u++)
                        {
                            int code=Mathf.Clamp(Mathf.RoundToInt((GridHeights.Read(values,(x*(n-1)+u)*fx,h-1-(row*(n-1)+y)*fy)-low)/tall*65535),0,65535), at=(y*n+u)*2;
                            bytes[at]=(byte)code; bytes[at+1]=(byte)(code>>8);
                        }
                    });
                    File.WriteAllBytes($"{folder}/{x}_{row}.r16",bytes);
                    var part=new Texture2D(m,m,TextureFormat.RGB24,false);
                    var colours=new Color[m*m];
                    for(int v=0;v<m;v++) for(int u=0;u<m;u++)
                    {
                        float px=(x+(float)u/(m-1))/o.tiles, py=1-(row+1-(float)v/(m-1))/rows;
                        if(cover) { colours[v*m+u]=cover.GetPixelBilinear(px,py); continue; }
                        double gx=px*(w-1), gy=py*(h-1), e=Math.Max(1,(w-1.0)/(o.tiles*m));
                        float at=GridHeights.Read(values,gx,gy), dx=GridHeights.Read(values,Math.Min(w-1,gx+e),gy)-at, dy=GridHeights.Read(values,gx,Math.Min(h-1,gy+e))-at;
                        float slope=Mathf.Sqrt(dx*dx+dy*dy)/(float)(e*o.width/(w-1)), share=(at-low)/tall;
                        var ground=Color.Lerp(new Color(.29f,.35f,.2f),new Color(.5f,.45f,.33f),Mathf.SmoothStep(0,1,share*1.4f));
                        colours[v*m+u]=Color.Lerp(ground,new Color(.45f,.44f,.43f),Mathf.InverseLerp(.5f,1,slope));
                    }
                    part.SetPixels(colours);
                    File.WriteAllBytes($"{folder}/{x}_{row}.png",part.EncodeToPNG());
                    UnityEngine.Object.DestroyImmediate(part);
                }
                string N(float v) => v.ToString("R",System.Globalization.CultureInfo.InvariantCulture);
                File.WriteAllText(home+"/terrain.json",$"{{\"version\":1,\"columns\":{o.tiles},\"rows\":{rows},\"resolution\":{n},\"colorResolution\":{m},\"tileSize\":{N(size)},\"originX\":0,\"originZ\":0,\"baseY\":{N(low)},\"height\":{N(tall)},\"rowOrder\":\"north-to-south\",\"encoding\":\"uint16-le\",\"frameId\":\"\"}}");
                return TerrainImporter.Import(home+"/terrain.json");
            }
            finally
            {
                EditorUtility.ClearProgressBar();
                if(cover) UnityEngine.Object.DestroyImmediate(cover);
                if(Directory.Exists(home)) Directory.Delete(home,true);
            }
        }
    }
}
