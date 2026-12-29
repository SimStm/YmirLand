using System.IO;
using System.IO.Compression;
using System.Threading.Tasks;
using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>The heights of a tile at the resolution of the grid. A tile of open sea may hold fewer samples: it is read
    /// as if it had them all, and gets them when something is written on it.</summary>
    static class TileSamples
    {
        public static float[,] Read(TerrainData data,int n)
        {
            int few=data.heightmapResolution;
            var own=data.GetHeights(0,0,few,few);
            if(few==n) return own;
            var all=new float[n,n];
            float step=(few-1f)/(n-1);
            Parallel.For(0,n,y=>
            {
                int j=Mathf.Min((int)(y*step),few-2); float v=y*step-j;
                for(int x=0;x<n;x++)
                {
                    int i=Mathf.Min((int)(x*step),few-2); float u=x*step-i;
                    all[y,x]=Mathf.Lerp(Mathf.Lerp(own[j,i],own[j,i+1],u),Mathf.Lerp(own[j+1,i],own[j+1,i+1],u),v);
                }
            });
            return all;
        }

        public static void Write(TerrainData data,int n,float[,] values)
        {
            if(data.heightmapResolution!=n)
            {   // Unity changes the size of a terrain together with its resolution.
                var size=data.size; data.heightmapResolution=n; data.size=size;
            }
            data.SetHeights(0,0,values);
        }

        /// <summary>The samples of a tile file, from north to south: the plain 16 bits, or the differences between
        /// neighbours, deflated.</summary>
        public static ushort[] Open(string file,int n,bool packed)
        {
            var bytes=new byte[n*n*2]; var codes=new ushort[n*n];
            if(!packed)
            {
                if(new FileInfo(file).Length!=bytes.Length) throw new InvalidDataException($"{Path.GetFileName(file)} has the wrong size.");
                System.Buffer.BlockCopy(File.ReadAllBytes(file),0,codes,0,bytes.Length);
                return codes;
            }
            using(var stream=new DeflateStream(new MemoryStream(File.ReadAllBytes(file)),CompressionMode.Decompress))
                for(int at=0,got;at<bytes.Length;at+=got)
                    if((got=stream.Read(bytes,at,bytes.Length-at))<1) throw new InvalidDataException($"{Path.GetFileName(file)} is damaged.");
            for(int y=0,k=0;y<n;y++)
            {
                int run=0;
                for(int x=0;x<n;x++,k++)
                {
                    int code=bytes[k]|bytes[n*n+k]<<8;
                    run+=(code>>1)^-(code&1);
                    codes[k]=(ushort)(run+(y>0?codes[k-n]:0));
                }
            }
            return codes;
        }
    }
}
