using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>Checks a grid after an import: size, heights, borders between tiles, textures and roads.</summary>
    public static class GridReport
    {
        public sealed class Line { public string name, value; public bool good=true; public string help=""; }

        public static List<Line> Of(TerrainGrid grid)
        {
            var lines=new List<Line>();
            void Say(string name,string value,bool good=true,string help="") => lines.Add(new Line{name=name,value=value,good=good,help=help});
            if(!grid || grid.tiles==null || grid.tiles.Length==0) { Say("Terrain","no tiles",false); return lines; }
            int missing=grid.tiles.Count(t=>!t || !t.terrainData);
            if(missing>0) { Say("Tiles",$"{missing} of {grid.tiles.Length} missing",false,"Import the terrain again."); return lines; }
            var data=grid.tiles[0].terrainData; var range=GridHeights.Extremes(grid);
            int n=grid.Samples, few=grid.tiles.Count(t=>t.terrainData.heightmapResolution<n);
            Say("Size",$"{grid.columns*data.size.x/1000:0.00} x {grid.rows*data.size.z/1000:0.00} km, one unit is one meter");
            Say("Tiles",$"{grid.columns} x {grid.rows} of {data.size.x:0} m, {n} samples, one every {data.size.x/(n-1):0.0#} m{(few>0?$", {few} of open sea with fewer":"")}");
            Say("Heights",$"{range.x:0.0} to {range.y:0.0} m",range.y-range.x>.01f,"The ground is flat. Check the source of the heights.");
            var seams=GridHeights.Check(grid);
            Say("Borders",seams.worst<=0?$"all {seams.borders} meet":$"{seams.open} of {seams.borders} do not meet, up to {seams.worst:0.###} m",seams.worst<=0,"Weld Seams joins them.");
            if(seams.paint>.05f) Say("Paint on borders",$"differs by up to {seams.paint*100:0}%",false,"Weld Seams joins it.");
            int layers=grid.tiles.Max(t=>t.terrainData.terrainLayers.Length);
            Say("Textures",layers==1 && Ground.PictureOf(grid.tiles[0])?"the picture of the map":$"{layers} layers",layers<=8,"More than 8 layers are drawn twice, and HDRP shows only 8.");
            var land=LandMap.Of(grid);
            if(land) Say("Land classes",string.Join(", ",land.classes.Where(c=>c.percent>=1).OrderByDescending(c=>c.percent).Take(5).Select(c=>$"{c.name} {c.percent:0}%")));
            Roads(grid,Say);
            return lines;
        }

        /// <summary>Points in the middle of the roads against the ground right below them.</summary>
        static void Roads(TerrainGrid grid,System.Action<string,string,bool,string> say)
        {
            var roads=grid.transform.Cast<Transform>().Where(t=>t.name.StartsWith("YmirLand Roads")).SelectMany(t=>t.GetComponentsInChildren<MeshFilter>(true)).Where(f=>f.sharedMesh).ToArray();
            if(roads.Length==0) return;
            var gaps=new List<float>();
            int step=Mathf.Max(1,roads.Length/2000);
            for(int i=0;i<roads.Length;i+=step)
            {
                var at=roads[i].transform; var points=roads[i].sharedMesh.vertices;
                for(int k=0;k<points.Length;k+=Mathf.Max(1,points.Length/8))
                {
                    var p=at.TransformPoint(points[k]); var local=p-grid.transform.position; float size=grid.tiles[0].terrainData.size.x;
                    var tile=grid.At(Mathf.FloorToInt(local.x/size),grid.rows-1-Mathf.FloorToInt(local.z/size));
                    if(tile) gaps.Add(p.y-tile.SampleHeight(p)-tile.transform.position.y);
                }
            }
            if(gaps.Count==0) { say("Roads",$"{roads.Length}, none over the terrain",false,"The roads and the terrain come from different areas."); return; }
            gaps.Sort();
            float buried=gaps.Count(g=>g<-.02f)*100f/gaps.Count, flying=gaps.Count(g=>g>2)*100f/gaps.Count;
            say("Roads",$"{roads.Length}, {gaps[gaps.Count/2]:0.00} m over the ground, {buried:0.0}% below it, {flying:0.0}% more than 2 m above",buried<1,"Import the roads with the option that levels the ground.");
        }

        public static string Text(TerrainGrid grid) => string.Join("\n",Of(grid).Select(l=>$"{(l.good?"OK ":"!! ")}{l.name}: {l.value}{(l.good || l.help==""?"":". "+l.help)}"));
    }
}
