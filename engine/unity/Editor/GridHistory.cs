using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>Undo and redo for work on many tiles. Unity keeps no copy of the painting of a terrain when its layers change,
    /// so the state of each touched tile goes to a file in the Temp folder of the project, and Undo brings it back.</summary>
    public sealed class GridHistory : ScriptableObject
    {
        public int step;
        static GridHistory me;
        static int seen;
        static readonly Dictionary<int,TerrainData[]> touched=new Dictionary<int,TerrainData[]>();   // by the step before the work
        static readonly Dictionary<int,(TerrainGrid grid,float y)> places=new Dictionary<int,(TerrainGrid,float)>();
        const string Home="Temp/YmirLandUndo/";

        /// <summary>Call before changing the tiles.</summary>
        public static void Record(TerrainGrid grid,IEnumerable<Terrain> tiles,string name)
        {
            if(Application.isBatchMode && !me && !Testing) return;
            if(!me)
            {
                me=CreateInstance<GridHistory>(); me.hideFlags=HideFlags.HideAndDontSave; seen=0;
                if(Directory.Exists(Home)) Directory.Delete(Home,true);
                Undo.undoRedoPerformed-=Back; Undo.undoRedoPerformed+=Back;
            }
            var data=tiles.Select(t=>t.terrainData).ToArray();
            touched[me.step]=data; places[me.step]=(grid,grid.transform.position.y);
            foreach(int later in touched.Keys.Where(k=>k>me.step).ToArray()) { touched.Remove(later); if(Directory.Exists(Home+later)) Directory.Delete(Home+later,true); }
            Save(me.step,data);
            Undo.RegisterCompleteObjectUndo(me,name);
            seen=++me.step;
            if(Directory.Exists(Home+seen)) Directory.Delete(Home+seen,true);
        }

        internal static bool Testing;

        static void Back()
        {
            if(!me || me.step==seen) return;
            int from=seen, to=me.step;
            // One step at a time: each knows only the tiles it changed.
            while(from!=to)
            {
                int low=to<from?from-1:from;
                if(!touched.TryGetValue(low,out var data)) break;
                var place=places[low];
                float y=place.grid?place.grid.transform.position.y:0;
                Save(from,data,"_"+low); Load(to<from?from-1:from+1,data,to<from?"":"_"+low);
                if(place.grid) { var at=place.grid.transform.position; at.y=place.y; place.grid.transform.position=at; places[low]=(place.grid,y); }
                from+=to<from?-1:1;
            }
            seen=to;
        }

        static string Name(TerrainData data) => AssetDatabase.AssetPathToGUID(AssetDatabase.GetAssetPath(data));

        static void Save(int step,TerrainData[] tiles,string mark="")
        {
            string folder=Home+step+mark;
            Directory.CreateDirectory(folder);
            foreach(var data in tiles) using(var file=new BinaryWriter(File.Create($"{folder}/{Name(data)}")))
            {
                int n=data.heightmapResolution, m=data.alphamapResolution;
                var heights=data.GetHeights(0,0,n,n);
                var layers=data.terrainLayers;
                file.Write(n); file.Write(data.size.y); file.Write(m); file.Write(layers.Length);
                foreach(var layer in layers) file.Write(AssetDatabase.GetAssetPath(layer));
                var line=new byte[n*2];
                for(int y=0;y<n;y++)
                {
                    for(int x=0;x<n;x++) { int code=Mathf.RoundToInt(heights[y,x]*65535); line[2*x]=(byte)code; line[2*x+1]=(byte)(code>>8); }
                    file.Write(line);
                }
                if(layers.Length==0) continue;
                var maps=data.GetAlphamaps(0,0,m,m);
                line=new byte[m*layers.Length];
                for(int y=0;y<m;y++)
                {
                    for(int x=0,i=0;x<m;x++) for(int k=0;k<layers.Length;k++) line[i++]=(byte)Mathf.RoundToInt(maps[y,x,k]*255);
                    file.Write(line);
                }
            }
        }

        static void Load(int step,TerrainData[] tiles,string mark="")
        {
            string folder=Home+step+mark;
            foreach(var data in tiles)
            {
                if(!data || !File.Exists($"{folder}/{Name(data)}")) continue;
                using(var file=new BinaryReader(File.OpenRead($"{folder}/{Name(data)}")))
                {
                    int n=file.ReadInt32(); float tall=file.ReadSingle(); int m=file.ReadInt32();
                    var layers=new TerrainLayer[file.ReadInt32()];
                    for(int i=0;i<layers.Length;i++) layers[i]=AssetDatabase.LoadAssetAtPath<TerrainLayer>(file.ReadString());
                    var heights=new float[n,n];
                    for(int y=0;y<n;y++) { var line=file.ReadBytes(n*2); for(int x=0;x<n;x++) heights[y,x]=(line[2*x]|line[2*x+1]<<8)/65535f; }
                    data.size=new Vector3(data.size.x,tall,data.size.z);
                    TileSamples.Write(data,n,heights);
                    data.terrainLayers=layers;
                    if(layers.Length>0)
                    {
                        if(data.alphamapResolution!=m) data.alphamapResolution=m;
                        var maps=new float[m,m,layers.Length];
                        for(int y=0;y<m;y++) { var line=file.ReadBytes(m*layers.Length); for(int x=0,i=0;x<m;x++) for(int k=0;k<layers.Length;k++) maps[y,x,k]=line[i++]/255f; }
                        data.SetAlphamaps(0,0,maps);
                    }
                    EditorUtility.SetDirty(data);
                }
            }
        }
    }
}
