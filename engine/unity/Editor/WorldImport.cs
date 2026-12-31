using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>What an export has to offer, read once: large maps take seconds to open.</summary>
    [Serializable]
    public sealed class WorldSummary
    {
        public string terrain, city;   // paths; city is empty without roads and buildings
        public string frameId;
        public int columns, rows, resolution;
        public float tileSize;
        public int roads, buildings, trees;
        public int[] leaves=new int[4];   // trees of each TreeKind; the first are those whose type the map does not tell
        public double roadLength;      // metres
        public bool surfaceRoads;      // not only tunnels and bridges
        public bool placed;            // the map says where it is
        public double latitude, longitude;

        public bool Found => !string.IsNullOrEmpty(terrain);
        public float Side => tileSize*Mathf.Max(columns,rows);

        /// <summary>Whether this is the export a grid came from. An invented terrain has no name to tell by.</summary>
        public bool Is(TerrainGrid grid) => grid && !string.IsNullOrEmpty(frameId) && grid.frameId==frameId && grid.columns==columns && grid.rows==rows;
    }

    public enum RoadChoice { ArcadeRoadBuilder, Simple, None }
    public enum BuildingChoice { Simple, Modular, None }

    /// <summary>A whole world in one go: terrain, roads, buildings, trees, and the split into tiles. The order matters,
    /// because roads level the ground that buildings and trees stand on.</summary>
    public static class WorldImport
    {
        public sealed class Options
        {
            public WorldSummary from;
            public RoadChoice roads=RoadChoice.Simple;
            /// <summary>Roads of Arcade Road Builder in parts, so that some tiles can be edited alone later.</summary>
            public bool inParts;
            public BuildingChoice buildings=BuildingChoice.Simple;
            /// <summary>Models for the trees of the map. Null or empty: no trees.</summary>
            public CityImporter.TreePalette trees;
            /// <summary>Split the world into tiles that load by distance at the end.</summary>
            public bool split;
            public Streaming.Options streaming;
        }

        /// <summary>What there is so far. It is filled along the way, so what was finished is known after a Cancel too.</summary>
        public sealed class Result
        {
            public TerrainGrid grid;
            public TerrainStreamer world;
            public readonly List<string> made=new List<string>();
            /// <summary>The roads go on in the Import Map window of Arcade Road Builder. Run again when they are ready, for the rest.</summary>
            public bool roadsInParts;
        }

        internal const string City="YmirLand City", Roads="YmirLand Roads", Trees="YmirLand Vegetation";

        public static bool HasRoads(TerrainGrid grid) => grid && (grid.transform.Find(Roads) || CityImporter.ArcadeShapes(grid));
        public static bool HasBuildings(TerrainGrid grid) => grid && grid.transform.Find(City);
        public static bool HasTrees(TerrainGrid grid) => grid && grid.transform.Find(Trees);

        /// <summary>Reads what is in an export: the terrain.json, and the city.json beside it or one folder up.</summary>
        public static WorldSummary Look(string terrain,string city=null)
        {
            var found=TerrainImporter.Look(terrain);
            if(string.IsNullOrEmpty(city))
            {
                string home=Path.GetDirectoryName(Path.GetFullPath(terrain));
                foreach(string at in new[]{home,Path.GetDirectoryName(home)})
                    if(at!=null && File.Exists(Path.Combine(at,"city.json"))) { city=Path.Combine(at,"city.json"); break; }
                if(string.IsNullOrEmpty(city)) return found;
                // Found by its place only: one of another area is not for this terrain.
                var other=CityImporter.Look(city,found);
                return other??found;
            }
            return CityImporter.Look(city,found)??throw new InvalidDataException("This city.json is of another area. Choose the one of the same export as the terrain.");
        }

        static bool Wants(Options o,TerrainGrid grid,out bool roads,out bool buildings,out bool trees)
        {
            roads=o.roads!=RoadChoice.None && o.from.surfaceRoads && !HasRoads(grid);
            buildings=o.buildings!=BuildingChoice.None && o.from.buildings>0 && !HasBuildings(grid);
            trees=o.trees!=null && o.trees.Any && o.from.trees>0 && !HasTrees(grid);
            return roads || buildings || trees;
        }

        /// <summary>The stages that Run will go through, for an estimate. The grid is null for a terrain that is not in the scene.</summary>
        public static ImportJob.Stage[] Stages(Options o,TerrainGrid grid=null)
        {
            if(!o.from.Is(grid)) grid=null;
            var list=new List<ImportJob.Stage>();
            if(!grid) list.AddRange(TerrainImporter.StagesOf(o.from.terrain));
            Wants(o,grid,out bool roads,out bool buildings,out bool trees);
            bool arcade=roads && o.roads==RoadChoice.ArcadeRoadBuilder && CityImporter.ArcadeRoadsInstalled;
            bool level=!arcade && !CityImporter.ArcadeShapes(grid) && !(grid && grid.roadsLevelled);
            void Add(ImportJob.Stage[] stages)
            {   // The first layer levels the ground, and the others find it done.
                foreach(var s in stages) if(s.key!="level" || level) list.Add(s);
                level=false;
            }
            if(roads) Add(CityImporter.Stages(o.from,grid,true,false,false,arcade));
            if(buildings) Add(CityImporter.Stages(o.from,grid,false,false,o.buildings==BuildingChoice.Modular,arcade));
            if(trees) Add(CityImporter.Stages(o.from,grid,false,true,false,arcade));
            if(o.split) list.AddRange(Streaming.Stages(o.from.columns*o.from.rows,arcade || CityImporter.ArcadeShapes(grid)));
            return list.ToArray();
        }

        /// <summary>Says now what would only fail at the end.</summary>
        static void Check(Options o,TerrainGrid grid)
        {
            if(o.from==null || !o.from.Found) throw new InvalidDataException("Choose an export first.");
            if(Application.isPlaying) throw new InvalidDataException("Leave Play mode first.");
            if(o.roads==RoadChoice.ArcadeRoadBuilder && !HasRoads(grid) && o.from.surfaceRoads && !CityImporter.ArcadeRoadsInstalled) throw new InvalidDataException("Arcade Road Builder is not in this project. Choose simple roads.");
            if(!o.split) return;
            bool arcade=o.roads==RoadChoice.ArcadeRoadBuilder && o.from.surfaceRoads || CityImporter.ArcadeShapes(grid);
            if(arcade && !CityImporter.ArcadeSplits) throw new InvalidDataException(Streaming.NeedsNewer);
            var scene=grid?grid.gameObject.scene:UnityEngine.SceneManagement.SceneManager.GetActiveScene();
            if(string.IsNullOrEmpty(scene.path)) throw new InvalidDataException("Save the scene first. The tiles go to a folder beside it.");
        }

        /// <summary>Imports what is chosen and is not there yet. With the grid of the same export only the missing layers
        /// come, so a run that was cancelled can go on.</summary>
        public static void Run(Options o,Result result,TerrainGrid grid=null)
        {
            if(!o.from.Is(grid)) grid=null;
            Check(o,grid);
            result.grid=grid;
            bool before=CityImporter.ArcadeRoads;
            int step=0, steps=0;
            Wants(o,grid,out bool roads,out bool buildings,out bool trees);
            foreach(bool one in new[]{!grid,roads,buildings,trees,o.split}) if(one) steps++;
            void Next() => ImportJob.Place=steps>1?$"{++step} of {steps}, ":"";
            try
            {
                if(!grid)
                {
                    Next();
                    result.grid=grid=TerrainImporter.Import(o.from.terrain);
                    UnityEditor.Undo.RegisterCreatedObjectUndo(grid.gameObject,"Import terrain");
                    result.made.Add("terrain");
                }
                if(roads)
                {
                    Next();
                    CityImporter.ArcadeRoads=o.roads==RoadChoice.ArcadeRoadBuilder;
                    var fits=CityImporter.RoadsFit(o.from.city,grid,o.inParts);
                    if(fits==CityImporter.Fit.Cancel) throw new OperationCanceledException();
                    // Buildings stand on the ground that the roads shape, so they wait.
                    if(fits==CityImporter.Fit.InParts) { result.roadsInParts=true; return; }
                    Layer(CityImporter.Import(o.from.city,grid,true),grid);
                    result.made.Add("roads");
                }
                if(buildings)
                {
                    Next();
                    Layer(CityImporter.Import(o.from.city,grid,false,(GameObject)null,o.buildings==BuildingChoice.Modular),grid);
                    result.made.Add("buildings");
                }
                if(trees)
                {
                    Next();
                    Layer(CityImporter.Import(o.from.city,grid,false,o.trees),grid);
                    result.made.Add("trees");
                }
                if(o.split)
                {
                    Next();
                    result.world=Streaming.Build(grid,o.streaming);
                    result.grid=null;
                    result.made.Add("tiles");
                }
            }
            finally { CityImporter.ArcadeRoads=before; ImportJob.Place=""; }
        }

        static void Layer(GameObject made,TerrainGrid grid)
        {
            if(made && made!=grid.roadNetwork) UnityEditor.Undo.RegisterCreatedObjectUndo(made,"Import city layer");   // the network registers itself
        }
    }
}
