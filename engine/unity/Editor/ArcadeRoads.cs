using System;
using System.IO;
using System.Reflection;
using System.Collections.Generic;
using Unity.Mathematics;
using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;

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

        /// <summary>Pavement marks, traffic lights and the side to drive on. Automatic reads the country from the map.</summary>
        public enum StreetLook { Automatic, Plain, Brazil, UnitedStates, Canada, Japan, Australia, Europe, UnitedKingdom }

        public static StreetLook ArcadeLook
        {
            get => (StreetLook)SessionState.GetInt("YmirLand.ArcadeLook",0);
            set => SessionState.SetInt("YmirLand.ArcadeLook",(int)value);
        }

        const string ArcadeStreetsMenu="Tools/YmirLand/Sidewalks and Street Objects";

        /// <summary>Sidewalks, lamps, benches, litter bins, traffic lights and signs in Arcade Road Builder.</summary>
        public static bool ArcadeStreets
        {
            get => SessionState.GetBool("YmirLand.ArcadeStreets",true);
            set => SessionState.SetBool("YmirLand.ArcadeStreets",value);
        }

        [MenuItem(ArcadeStreetsMenu,false,45)]
        static void ToggleArcadeStreets() => ArcadeStreets=!ArcadeStreets;

        [MenuItem(ArcadeStreetsMenu,true)]
        static bool ToggleArcadeStreetsCheck() { Menu.SetChecked(ArcadeStreetsMenu,ArcadeStreets); return ArcadeRoads && ArcadeSettings!=null; }

        const string LookMenu="Tools/YmirLand/Street Look/";
        [MenuItem(LookMenu+"Automatic (country of the map)",false,46)] static void LookAutomatic() => ArcadeLook=StreetLook.Automatic;
        [MenuItem(LookMenu+"Automatic (country of the map)",true)] static bool LookAutomaticCheck() => LookCheck("Automatic (country of the map)",StreetLook.Automatic);
        [MenuItem(LookMenu+"Plain",false,60)] static void LookPlain() => ArcadeLook=StreetLook.Plain;
        [MenuItem(LookMenu+"Plain",true)] static bool LookPlainCheck() => LookCheck("Plain",StreetLook.Plain);
        [MenuItem(LookMenu+"Brazil",false,61)] static void LookBrazil() => ArcadeLook=StreetLook.Brazil;
        [MenuItem(LookMenu+"Brazil",true)] static bool LookBrazilCheck() => LookCheck("Brazil",StreetLook.Brazil);
        [MenuItem(LookMenu+"United States",false,62)] static void LookUnitedStates() => ArcadeLook=StreetLook.UnitedStates;
        [MenuItem(LookMenu+"United States",true)] static bool LookUnitedStatesCheck() => LookCheck("United States",StreetLook.UnitedStates);
        [MenuItem(LookMenu+"Canada",false,63)] static void LookCanada() => ArcadeLook=StreetLook.Canada;
        [MenuItem(LookMenu+"Canada",true)] static bool LookCanadaCheck() => LookCheck("Canada",StreetLook.Canada);
        [MenuItem(LookMenu+"Japan",false,64)] static void LookJapan() => ArcadeLook=StreetLook.Japan;
        [MenuItem(LookMenu+"Japan",true)] static bool LookJapanCheck() => LookCheck("Japan",StreetLook.Japan);
        [MenuItem(LookMenu+"Australia",false,65)] static void LookAustralia() => ArcadeLook=StreetLook.Australia;
        [MenuItem(LookMenu+"Australia",true)] static bool LookAustraliaCheck() => LookCheck("Australia",StreetLook.Australia);
        [MenuItem(LookMenu+"Europe",false,66)] static void LookEurope() => ArcadeLook=StreetLook.Europe;
        [MenuItem(LookMenu+"Europe",true)] static bool LookEuropeCheck() => LookCheck("Europe",StreetLook.Europe);
        [MenuItem(LookMenu+"United Kingdom",false,67)] static void LookUnitedKingdom() => ArcadeLook=StreetLook.UnitedKingdom;
        [MenuItem(LookMenu+"United Kingdom",true)] static bool LookUnitedKingdomCheck() => LookCheck("United Kingdom",StreetLook.UnitedKingdom);
        static bool LookCheck(string name,StreetLook look) { Menu.SetChecked(LookMenu+name,ArcadeLook==look); return ArcadeRoads && ArcadeSettings!=null; }

        /// <summary>The look the roads of this map get: the chosen one, else the one of its country.</summary>
        public static StreetLook LookOf(double latitude,double longitude) => ArcadeLook!=StreetLook.Automatic ? ArcadeLook :
            Enum.TryParse(Countries.At(latitude,longitude),out StreetLook look) ? look : StreetLook.Plain;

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

        // Newer versions of the asset: all choices in one object.
        static Type ArcadeSettings => Type.GetType("ArcadeRoadBuilder.Editor.ARBImportSettings, ArcadeRoadBuilder.Editor");

        // Versions with Import in Parts: opens the window of the asset with a map file.
        static MethodInfo ArcadeOpenInParts => ArcadeSettings==null ? null : Arcade("ArcadeRoadBuilder.Editor","Editor.ARBImportWindow","OpenInParts",typeof(string),ArcadeSettings);

        /// <summary>Whether the asset shapes this terrain: as a network of the scene, or as a map in parts beside it.</summary>
        internal static bool ArcadeShapes(TerrainGrid grid)
        {
            if(!grid) return false;
            if(grid.roadNetwork) return true;
            var parts=Arcade("ArcadeRoadBuilder.Editor","Editor.ARBImportWindow","HasParts",typeof(Scene));
            return parts!=null && (bool)parts.Invoke(null,new object[]{ArcadeHome(grid)});
        }

        /// <summary>The scene the parts of a map belong to. The grid of a streamed terrain is in a scene of its own.</summary>
        internal static Scene ArcadeHome(TerrainGrid grid)
        {
            var world=StreamedWorld.Of(grid);
            return world?world.gameObject.scene:grid.gameObject.scene;
        }

        static object ArcadeImported(Scene home) => Type.GetType("ArcadeRoadBuilder.Editor.ARBPartImport, ArcadeRoadBuilder.Editor")?.GetMethod("Find",new[]{typeof(Scene)})?.Invoke(null,new object[]{home});

        /// <summary>The scenes with the parts of a map that was imported in parts, open or not. Empty for any other scene.</summary>
        internal static string[] ArcadeParts(Scene home)
        {
            object import=ArcadeImported(home);
            if(import==null) return Array.Empty<string>();
            var type=import.GetType(); var made=new string[(int)type.GetProperty("Done").GetValue(import)]; var path=type.GetMethod("ScenePath");
            for(int i=0;i<made.Length;i++) made[i]=(string)path.Invoke(import,new object[]{i});
            return made;
        }

        /// <summary>Whether every part of the map of a scene is there.</summary>
        internal static bool ArcadeComplete(Scene home) => ArcadeImported(home) is object import && (bool)import.GetType().GetProperty("Complete").GetValue(import);

        /// <summary>The road networks in a scene.</summary>
        internal static GameObject[] ArcadeNetworks(Scene scene)
        {
            var type=Type.GetType("ArcadeRoadBuilder.ARBRoadNetwork, ArcadeRoadBuilder"); var found=new List<GameObject>();
            if(type!=null) foreach(var root in scene.GetRootGameObjects()) foreach(var network in root.GetComponentsInChildren(type)) found.Add(network.gameObject);
            return found.ToArray();
        }

        // Versions that copy finished roads into independent objects: scene, network or null, number of the tile at a place, what to do with each piece
        static MethodInfo ArcadeCut => Arcade("ArcadeRoadBuilder.Editor","Editor.ARBRoadPieces","Cut",typeof(Scene),typeof(GameObject),typeof(Func<Vector3,int>),typeof(Action<int,GameObject>));

        /// <summary>Whether the installed version can hand over its roads a tile at a time.</summary>
        internal static bool ArcadeSplits => ArcadeCut!=null;

        /// <summary>Copies finished roads into objects, for each tile: those of a network, or without one those of the map in parts of a scene. The network does not change.</summary>
        internal static void ArcadePieces(Scene home,GameObject network,Func<Vector3,int> tileOf,Action<int,GameObject> made)
        {
            try { ArcadeCut.Invoke(null,new object[]{home,network?network:null,tileOf,made}); }
            catch(TargetInvocationException e) when(e.InnerException is InvalidOperationException told) { throw new InvalidDataException("Arcade Road Builder: "+told.Message,told); }
            catch(TargetInvocationException e) { System.Runtime.ExceptionServices.ExceptionDispatchInfo.Capture(e.InnerException).Throw(); }
        }

        internal enum Fit { Whole, InParts, Cancel }

        /// <summary>Whether the installed version can import a map in parts.</summary>
        internal static bool ArcadeDivides => ArcadeOpenInParts!=null;

        /// <summary>Asks before roads that need more memory than there is, unless parts were chosen already. InParts: the window of the asset is open with them.</summary>
        internal static Fit RoadsFit(string path,TerrainGrid grid,bool inParts=false)
        {
            if(Application.isBatchMode || !ArcadeRoads || !ArcadeRoadsInstalled || ArcadeShapes(grid)) return Fit.Whole;
            var city=Read(path);
            int count=city.roads?.Length??0;
            float available=RoadMemory.Available;
            bool enough=RoadMemory.Needs(count)<=available;
            if(enough && !inParts) return Fit.Whole;
            // Parts are read by the asset itself, which does not stretch a map to a terrain of another size.
            var tile=grid.tiles[0].terrainData.size;
            bool parts=ArcadeOpenInParts!=null && Math.Abs(tile.x*grid.columns/city.frame.width_m-1)<1e-5 && Math.Abs(tile.z*grid.rows/city.frame.depth_m-1)<1e-5;
            if(!parts && enough) return EditorUtility.DisplayDialog("YmirLand","These roads cannot come in parts: the terrain has another size than the map, or Arcade Road Builder is an older version.","Import in One Piece","Cancel")?Fit.Whole:Fit.Cancel;
            if(!parts || !inParts)
            {
                string text=RoadMemory.Note(count,RoadMemory.Total,available,parts);
                if(!parts) return EditorUtility.DisplayDialog("Not enough memory",text,"Import Anyway","Cancel")?Fit.Whole:Fit.Cancel;
                int answer=EditorUtility.DisplayDialogComplex("Not enough memory",text,"Import in Parts...","Cancel","Import in One Piece Anyway");
                if(answer!=0) return answer==2?Fit.Whole:Fit.Cancel;
            }
            foreach(var t in grid.tiles)
            {
                Undo.RecordObject(t,"Import in parts");
                t.heightmapPixelError=Mathf.Min(t.heightmapPixelError,1);   // coarser terrain covers the pavement from afar
            }
            ArcadeOpenInParts.Invoke(null,new[]{path,ArcadeChoices(city.frame,out _)});
            return Fit.InParts;
        }

        static void ArcadeRun(Component network,object map,Frame frame)
        {
            var type=ArcadeSettings;
            var import=type==null ? null : Arcade("ArcadeRoadBuilder.Editor","Editor.ARBImportWindow","Import",null,null,type);
            if(import==null)
            {
                ArcadeImport.Invoke(null,new object[]{network,map,default(double2),ArcadePaths,true,true,.3f,"Assets/Road Types"});
                return;
            }
            import.Invoke(null,new[]{network,map,ArcadeChoices(frame,out string look)});
            Debug.Log("YmirLand: street look "+look+(ArcadeStreets ? ", with sidewalks and street objects." : "."));
        }

        /// <summary>The choices of the menu, as the settings of an import of the asset.</summary>
        static object ArcadeChoices(Frame frame,out string name)
        {
            var type=ArcadeSettings;
            var settings=Activator.CreateInstance(type);
            void Set(string field,object value) => type.GetField(field)?.SetValue(settings,value);
            var box=frame.requested_bbox_4326;
            var look=box!=null && box.Length==4 ? LookOf((box[0]+box[2])/2,(box[1]+box[3])/2) : ArcadeLook==StreetLook.Automatic ? StreetLook.Plain : ArcadeLook;
            var looks=Type.GetType("ArcadeRoadBuilder.Editor.ARBCountryLooks, ArcadeRoadBuilder.Editor");
            var country=Type.GetType("ArcadeRoadBuilder.Editor.ARBCountryLook, ArcadeRoadBuilder.Editor");
            bool known=looks!=null && country!=null && Enum.IsDefined(country,look.ToString());
            if(known) looks.GetMethod("Apply")?.Invoke(null,new[]{Enum.Parse(country,look.ToString()),settings});
            Set("paths",ArcadePaths);
            // Road types keep the lines of their country, so each look has its own folder.
            Set("typeFolder",known && look!=StreetLook.Plain ? "Assets/Road Types "+ObjectNames.NicifyVariableName(look.ToString()) : "Assets/Road Types");
            if(!ArcadeStreets) { Set("sidewalks",0f); Set("streetObjects",false); Set("signals",false); }
            name=(known ? look : StreetLook.Plain).ToString();
            return settings;
        }

        /// <summary>Whether the installed version has looks of countries, sidewalks and street objects.</summary>
        internal static bool ArcadeDresses => ArcadeSettings!=null;

        public static bool ArcadeRoadsInstalled => ArcadeRead!=null && ArcadeCreate!=null && (ArcadeImport!=null || ArcadeSettings!=null);

        /// <summary>Metres between the outermost roads, on the longer side.</summary>
        static double Spread(City city)
        {
            double west=double.MaxValue, east=double.MinValue, north=double.MaxValue, south=double.MinValue;
            foreach(var road in city.roads)
                if(road?.xyz!=null) for(int i=0;i+2<road.xyz.Length;i+=3)
                {
                    west=Math.Min(west,road.xyz[i]); east=Math.Max(east,road.xyz[i]);
                    north=Math.Min(north,road.xyz[i+2]); south=Math.Max(south,road.xyz[i+2]);
                }
            return Math.Max(east-west,south-north);
        }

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
            if(Spread(city)>120000)
                Debug.LogWarning("YmirLand: the roads of this map spread over more than 120 km, and the road network keeps positions in single precision: steps of 6 cm at 800 km from its centre. Export a city as its own area, or turn off "+ArcadeRoadsMenu.Replace("/"," > ")+" for roads that keep their centimetres.");
            if(ArcadeShapes(grid))
                throw new InvalidDataException("This scene already has a map in parts. To import again, choose Remove All Parts in the Import Map window of Arcade Road Builder first.");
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
                Stretch(map,(float)(width/city.frame.width_m),(float)(depth/city.frame.depth_m));
                network=(Component)ArcadeCreate.Invoke(null,null);
                if(network.GetType().GetField("terrains")?.GetValue(network) is List<Terrain> own) own.AddRange(grid.tiles);
                foreach(var t in grid.tiles)
                {
                    Undo.RecordObject(t,"Import road network");
                    // Undo removes the network whole, and nobody is left to give the relief back.
                    Undo.RegisterCompleteObjectUndo(t.terrainData,"Import road network");
                    t.heightmapPixelError=Mathf.Min(t.heightmapPixelError,1);   // coarser terrain covers the pavement from afar
                }
                ArcadeRun(network,map,city.frame);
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
