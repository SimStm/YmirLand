using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>What covers the ground of a grid: one class for each cell. Kept beside the terrain, for the Editor only.</summary>
    public sealed class LandMap : ScriptableObject
    {
        [Serializable] public sealed class Entry { public int id; public string name; public Color32 color; public float percent; }
        [Serializable] sealed class Item { public int id=0; public string name="", color=""; }
        [Serializable] sealed class Legend { public int version=0, resolution=0; public string rowOrder="", source="", credit=""; public Item[] classes=null; }

        public string source, credit;
        public int columns, rows, resolution;
        public Entry[] classes;
        [SerializeField, HideInInspector] byte[] packed;
        [NonSerialized] byte[] cells;

        /// <summary>The class at a cell of a tile. Rows go from south to north, as in a Terrain.</summary>
        public byte At(int tile,int x,int y) => Cells[(tile*resolution+(resolution-1-y))*resolution+x];

        /// <summary>All the tiles one after another, each from north to south.</summary>
        public byte[] Cells
        {
            get
            {
                if(cells!=null) return cells;
                var all=new byte[columns*rows*resolution*resolution];
                using(var stream=new DeflateStream(new MemoryStream(packed),CompressionMode.Decompress))
                    for(int at=0,got;at<all.Length;at+=got) if((got=stream.Read(all,at,all.Length-at))<1) throw new InvalidDataException("The land classes of this terrain are damaged. Import it again.");
                return cells=all;
            }
        }

        public static string PathIn(string folder) => folder+"/Land classes.asset";
        public static LandMap Of(TerrainGrid grid) => AssetDatabase.LoadAssetAtPath<LandMap>(PathIn(Ground.Folder(grid.tiles[0])));

        /// <summary>Reads land.json and the maps of the tiles beside a terrain.json. Null when the export has none.</summary>
        internal static LandMap Import(string terrainJson,string folder,int columns,int rows)
        {
            string home=Path.GetDirectoryName(terrainJson), list=Path.Combine(home,"land.json");
            if(!File.Exists(list)) return null;
            var legend=JsonUtility.FromJson<Legend>(File.ReadAllText(list));
            int n=legend.resolution;
            if(legend.version!=1 || n<2 || n>4097 || legend.classes==null || legend.rowOrder!="north-to-south") throw new InvalidDataException("Invalid YmirLand land.json");
            var all=new byte[columns*rows*n*n];
            var count=new long[256];
            var picture=new Texture2D(2,2,TextureFormat.R8,false,true);
            try
            {
                for(int t=0;t<columns*rows;t++)
                {
                    if(!picture.LoadImage(File.ReadAllBytes(Path.Combine(home,"tiles",$"{t%columns}_{t/columns}.land.png"))) || picture.width!=n || picture.height!=n)
                        throw new InvalidDataException($"Invalid land classes for tile {t%columns}, {t/columns}");
                    var pixels=picture.GetPixels32();
                    for(int y=0;y<n;y++) for(int x=0;x<n;x++) { byte c=pixels[y*n+x].r; all[(t*n+(n-1-y))*n+x]=c; count[c]++; }
                }
            }
            finally { DestroyImmediate(picture); }
            var map=CreateInstance<LandMap>();
            map.source=legend.source; map.credit=legend.credit; map.columns=columns; map.rows=rows; map.resolution=n; map.cells=all;
            var entries=new List<Entry>();
            foreach(var c in legend.classes)
            {
                if(c.id<1 || c.id>31 || !ColorUtility.TryParseHtmlString(c.color,out Color colour)) throw new InvalidDataException("Invalid class in land.json");
                entries.Add(new Entry{id=c.id,name=c.name,color=colour,percent=100f*count[c.id]/all.Length});
            }
            map.classes=entries.ToArray();
            var buffer=new MemoryStream();
            using(var stream=new DeflateStream(buffer,System.IO.Compression.CompressionLevel.Optimal,true)) stream.Write(all,0,all.Length);
            map.packed=buffer.ToArray();
            AssetDatabase.CreateAsset(map,PathIn(folder));
            return map;
        }
    }
}
