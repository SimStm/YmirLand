using System;
using System.IO;
using System.Reflection;
using System.Collections.Generic;
using Unity.Mathematics;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    public static partial class CityImporter
    {
        const string ArcadeRoadsMenu="Tools/YmirLand/Use Arcade Road Builder";

        /// <summary>Imports streets as an Arcade Road Builder network when that asset is in the project. Off, or without
        /// the asset, the package draws its own road splines.</summary>
        public static bool ArcadeRoads
        {
            get => SessionState.GetBool("YmirLand.ArcadeRoads",true);
            set => SessionState.SetBool("YmirLand.ArcadeRoads",value);
        }

        const string ArcadePathsMenu="Tools/YmirLand/Footways in Arcade Road Builder";

        /// <summary>Also gives Arcade Road Builder the footways, paths and steps of the map.</summary>
        public static bool ArcadePaths
        {
            get => SessionState.GetBool("YmirLand.ArcadePaths",true);
            set => SessionState.SetBool("YmirLand.ArcadePaths",value);
        }

        [MenuItem(ArcadePathsMenu,false,44)]
        static void ToggleArcadePaths() => ArcadePaths=!ArcadePaths;

        [MenuItem(ArcadePathsMenu,true)]
        static bool ToggleArcadePathsCheck() { Menu.SetChecked(ArcadePathsMenu,ArcadePaths); return ArcadeRoads && ArcadeRoadsInstalled; }

        [MenuItem(ArcadeRoadsMenu,false,43)]
        static void ToggleArcadeRoads() => ArcadeRoads=!ArcadeRoads;

        [MenuItem(ArcadeRoadsMenu,true)]
        static bool ToggleArcadeRoadsCheck()
        {
            bool installed=ArcadeRoadsInstalled;
            Menu.SetChecked(ArcadeRoadsMenu,installed && ArcadeRoads);
            return installed;
        }

        // The asset is optional and not a package, so nothing here can be a compile-time reference.
        static MethodInfo Arcade(string assembly,string type,string method,params Type[] arguments)
        {
            var owner=Type.GetType("ArcadeRoadBuilder."+type+", "+assembly);
            foreach(var m in owner?.GetMethods(BindingFlags.Public|BindingFlags.Static)??Array.Empty<MethodInfo>())
            {
                if(m.Name!=method) continue;
                var p=m.GetParameters();
                bool same=p.Length==arguments.Length;
                for(int i=0;same && i<p.Length;i++) same=arguments[i]==null || p[i].ParameterType==arguments[i];
                if(same) return m;
            }
            return null;
        }
        static MethodInfo ArcadeRead => Arcade("ArcadeRoadBuilder","ARBMap","Read",typeof(string));
        static MethodInfo ArcadeCreate => Arcade("ArcadeRoadBuilder.Editor","Editor.ARBDefaults","CreateNetwork");
        // network, map, corner, footways, only inside the terrain, shape the terrain, tolerance in metres, folder of road types
        static MethodInfo ArcadeImport => Arcade("ArcadeRoadBuilder.Editor","Editor.ARBImportWindow","Import",
            null,null,typeof(double2),typeof(bool),typeof(bool),typeof(bool),typeof(float),typeof(string));

        public static bool ArcadeRoadsInstalled => ArcadeRead!=null && ArcadeCreate!=null && ArcadeImport!=null;

        static GameObject ArcadeNetwork(string path,City city,TerrainGrid grid,float width,float depth)
        {
            if(grid.roadNetwork)
                throw new InvalidDataException("This terrain already has an Arcade Road Builder network. To import again, delete the roads of \""+grid.roadNetwork.name+"\" first, which brings the relief back, and then the network.");
            foreach(var layer in new[]{"YmirLand City","YmirLand Vegetation"})
                if(grid.transform.Find(layer))
                {
                    Debug.LogWarning("YmirLand: the roads shape the terrain, and buildings or trees imported before them stay at the old height. Import roads first.");
                    break;
                }
            Undo.IncrementCurrentGroup();
            int group=Undo.GetCurrentGroup();
            // The asset places the map on the corner of every active terrain: only this grid may count.
            var others=new List<Terrain>();
            foreach(var t in Terrain.activeTerrains) if(Array.IndexOf(grid.tiles,t)<0) others.Add(t);
            Component network=null;
            try
            {
                foreach(var t in others) t.enabled=false;
                var map=ArcadeRead.Invoke(null,new object[]{File.ReadAllText(path)});
                Stretch(map,width/city.frame.width_m,depth/city.frame.depth_m);
                network=(Component)ArcadeCreate.Invoke(null,null);
                if(network.GetType().GetField("terrains")?.GetValue(network) is List<Terrain> own) own.AddRange(grid.tiles);
                foreach(var t in grid.tiles)
                {
                    Undo.RecordObject(t,"Import road network");
                    // Undo removes the network whole, and nobody is left to give the relief back.
                    Undo.RegisterCompleteObjectUndo(t.terrainData,"Import road network");
                    t.heightmapPixelError=Mathf.Min(t.heightmapPixelError,1);   // coarser terrain covers the pavement from afar
                }
                ArcadeImport.Invoke(null,new object[]{network,map,default(double2),ArcadePaths,true,true,.3f,"Assets/Road Types"});
                Undo.RecordObject(grid,"Import road network");
                grid.roadNetwork=network.gameObject;
                EditorUtility.SetDirty(grid);
                Undo.SetCurrentGroupName("Import road network");
                Undo.CollapseUndoOperations(group);
                return network.gameObject;
            }
            catch(Exception e)
            {
                if(network) UnityEngine.Object.DestroyImmediate(network.gameObject);
                throw new InvalidDataException("Arcade Road Builder could not import these roads: "+(e.InnerException??e).Message+
                    " Turn off "+ArcadeRoadsMenu.Replace("/"," > ")+" to use the YmirLand roads.",e);
            }
            finally { foreach(var t in others) if(t) t.enabled=true; }
        }

        /// <summary>The terrain is square; an area that is not has its city layers stretched to it, roads included.</summary>
        static void Stretch(object map,float x,float z)
        {
            if(Mathf.Abs(x-1)<1e-5f && Mathf.Abs(z-1)<1e-5f) return;
            var ways=(System.Collections.IEnumerable)map.GetType().GetField("ways").GetValue(map);
            foreach(var way in ways)
            {
                var points=(List<double2>)way.GetType().GetField("points").GetValue(way);
                for(int i=0;i<points.Count;i++) points[i]*=new double2(x,z);
            }
        }
    }
}
