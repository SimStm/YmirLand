using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.UIElements;
using UnityEngine;
using UnityEngine.UIElements;

namespace YmirLand.Editor
{
    /// <summary>One place to import a terrain, change its heights, weld its seams, texture it by rules, split it into
    /// scenes that load by distance and check the result. Everything it does is also a method of the package.</summary>
    public sealed class TerrainBuilderWindow : EditorWindow
    {
        public enum HeightTool { Move, Scale, Flatten, Smooth, Replace }

        [SerializeField] TerrainGrid grid;
        [SerializeField] TerrainStreamer world;   // of the grid when it was split, also while the grid is closed
        [SerializeField] List<int> chosen=new List<int>();
        [SerializeField] GroundPainter.View view=GroundPainter.View.Picture;
        [SerializeField] bool describe;
        [SerializeField] List<string> open=new List<string>{"World","Import","Textures"};
        [SerializeField] HeightmapImporter.Options heightmap=new HeightmapImporter.Options();

        [SerializeField] WorldSummary found=new WorldSummary();
        [SerializeField] bool roadsOff;
        [Tooltip("Divides the roads into scenes of their own, in the Import Map window of Arcade Road Builder, which opens. In a split world you can then open some tiles with their roads. In one piece, the roads only open with the whole world.")]
        [SerializeField] bool inParts;
        [SerializeField] BuildingChoice buildings=BuildingChoice.Simple;
        [Tooltip("Splits the world into tiles as soon as everything is in it. Near tiles load while the game runs and far ones show as a light mesh. The best way for terrains too large to keep in memory.")]
        [SerializeField] bool split;
        [Tooltip("Model for a tree whose leaves the map does not describe, and for the kinds left empty below.")]
        [SerializeField] GameObject anyTree;
        [Tooltip("Model for trees with broad leaves.")]
        [SerializeField] GameObject broadleaved;
        [Tooltip("Model for conifers.")]
        [SerializeField] GameObject needleleaved;
        [Tooltip("Model for palms.")]
        [SerializeField] GameObject palm;

        [Tooltip("What to do with the ground of the selected tiles. All tools treat them as one surface and leave the borders of the other tiles where they are.")]
        [SerializeField] HeightTool tool;
        [Tooltip("Meters to raise the ground. Below 0 lowers it.")]
        [SerializeField] float move=10;
        [Tooltip("Factor for the heights. 1.5 makes hills half as tall again and every slope steeper. Roads imported before do not follow.")]
        [SerializeField] float times=1.5f;
        [Tooltip("Height in meters that Scale keeps in place. 0 keeps the sea.")]
        [SerializeField] float around;
        [Tooltip("Height in meters to flatten to.")]
        [SerializeField] float level=10;
        [Tooltip("Radius in meters that Smooth averages. Larger rounds larger hills. Large radii take longer: 100 m on a 4K tile takes a few seconds.")]
        [SerializeField] float radius=20;
        [Tooltip("How much of the change to apply. 0 does nothing, 1 is all of it.")]
        [SerializeField,Range(0,1)] float share=1;
        [Tooltip("Meters over which the change fades towards the tiles that were not selected.")]
        [SerializeField] float fade=150;
        [Tooltip("Meters over which a weld spreads the correction on each side of a seam. 0 moves only the borders, which can leave a crease.")]
        [SerializeField] float weldFade=20;
        [Tooltip("Leaves the places you painted by hand since the last time as they are. Off paints everything again.")]
        [SerializeField] bool keepHandWork=true;
        [Tooltip("Meters around the player where the whole tile is loaded. 0 chooses it by the size of the tiles. Larger shows more detail far away and takes more memory.")]
        [SerializeField] float loadDistance;
        [Tooltip("Squares on each side of the light mesh that shows a tile while it is not loaded. 0 chooses it by the number of tiles.")]
        [SerializeField] int farDetail;
        [Tooltip("Keeps the road splines inside the scenes of the tiles. The game runs without them, and they take memory. The scene with the whole grid always has them.")]
        [SerializeField] bool keepSplines;

        GroundSet set;
        SerializedObject me, rules;
        VisualElement map, legend, options, ruleList, report;
        VisualElement game; SerializedObject streamer;   // fields of the world in the scene
        Label reach; Action told;   // what opens with the selected tiles, and the state of the world
        ScrollView cards;
        Label status, chosenText;
        readonly List<(VisualElement field,string words)> searched=new List<(VisualElement,string)>();
        readonly Dictionary<int,Texture2D> pictures=new Dictionary<int,Texture2D>();
        readonly Queue<int> waiting=new Queue<int>();
        int last=-1;
        string shared;
        static readonly Color Blue=new Color(.24f,.55f,.95f), Line=new Color(0,0,0,.35f);

        [MenuItem("Tools/YmirLand/Terrain Builder",false,1)]
        public static TerrainBuilderWindow Open()
        {
            var window=GetWindow<TerrainBuilderWindow>("Terrain Builder");
            window.minSize=new Vector2(760,480);
            var selected=Selection.activeGameObject?Selection.activeGameObject.GetComponentInParent<TerrainGrid>():null;
            if(selected) window.Use(selected);
            return window;
        }

        /// <summary>Shows a grid in the window.</summary>
        public void Use(TerrainGrid other) { if(grid!=other) { grid=other; chosen.Clear(); } world=StreamedWorld.Of(grid); emptied=!other; Redraw(); }
        /// <summary>Works on a world that was split into tiles.</summary>
        public void Use(TerrainStreamer other) { if(world!=other) chosen.Clear(); world=other; grid=StreamedWorld.Open(world); emptied=!other; Redraw(); }
        /// <summary>Selects tiles, in the order of TerrainGrid.tiles.</summary>
        public void Choose(IEnumerable<int> tiles) { chosen=tiles.Distinct().ToList(); Marks(); }
        public void Show(GroundPainter.View other) { view=other; Rebuild(); }
        /// <summary>Opens these cards and closes the others.</summary>
        public void OpenCards(params string[] names) { open=names.ToList(); Rebuild(); }

        void OnEnable() => Undo.undoRedoPerformed+=Redraw;

        bool emptied;   // the user emptied the field, so nothing is chosen for them
        string drawn;   // what the window shows, to notice when scenes open and close
        string Now => $"{(grid?grid.name:"")} {(world?world.folder:"")} {Has} {StreamedWorld.Open(world)} {string.Join(",",Some)}";
        /// <summary>The open tiles while only a part of the world is being edited.</summary>
        int[] Some => Split && grid && !Has?StreamedWorld.Editing(world):Array.Empty<int>();

        void OnHierarchyChange() { Meet(); if(Now!=drawn) Redraw(); }

        /// <summary>A split world and its editable grid come and go with their scenes. The only one there is needs no choosing.</summary>
        void Meet()
        {
            if(world) grid=StreamedWorld.Open(world);
            else if(grid) world=StreamedWorld.Of(grid);
            else if(!emptied)
            {
                var worlds=FindObjectsByType<TerrainStreamer>(FindObjectsSortMode.None); var grids=FindObjectsByType<TerrainGrid>(FindObjectsSortMode.None);
                if(worlds.Length==1 && grids.All(g=>StreamedWorld.Of(g)==worlds[0])) { world=worlds[0]; grid=StreamedWorld.Open(world); }
                else if(worlds.Length==0 && grids.Length==1) grid=grids[0];
            }
        }
        void OnDisable() { Undo.undoRedoPerformed-=Redraw; Forget(); }
        void Forget() { waiting.Clear(); foreach(var p in pictures.Values) if(p) DestroyImmediate(p); pictures.Clear(); }
        void Redraw() { Forget(); Rebuild(); }

        int Columns => Has?grid.columns:Split?world.columns:0;
        int Rows => Has?grid.rows:Split?world.rows:0;
        /// <summary>A world in tiles, whose grid may be open for editing or not.</summary>
        bool Split => world && world.tiles!=null && world.tiles.Length>0 && world.tiles.Length==world.columns*world.rows;
        bool Has => grid && grid.tiles!=null && grid.tiles.Length>0 && grid.tiles.All(t=>t && t.terrainData);

        public void CreateGUI() => Rebuild();

        void Rebuild()
        {
            var root=rootVisualElement;
            if(root==null) return;
            Meet(); drawn=Now;
            float scroll=cards!=null?cards.scrollOffset.y:0;
            root.Unbind(); root.Clear(); searched.Clear();
            me=new SerializedObject(this);
            set=Has?GroundSet.Of(grid):null;
            rules=set?new SerializedObject(set):null;
            chosen.RemoveAll(i=>i>=Columns*Rows);

            root.style.flexDirection=FlexDirection.Row;
            var left=new VisualElement{style={width=Length.Percent(50),minWidth=380,flexShrink=0,borderRightWidth=1,borderRightColor=Line}};
            var right=new VisualElement{style={flexGrow=1,flexShrink=1,paddingLeft=8,paddingRight=8,paddingTop=8,paddingBottom=6}};
            root.Add(left); root.Add(right);

            About(left);
            cards=new ScrollView{style={flexGrow=1}};
            left.Add(cards);
            if(Split) World(Card("World","A world split into tiles. While the game runs, near tiles load and far ones show as a light mesh. To change it, open the whole world or some of its tiles for editing, and update the tiles when you are done."));
            if(!Split || Has) Import(Card("Import","Brings a world that YmirLand exported for Unity into the scene, from top to bottom: terrain, roads, buildings and trees. At the end it can split the world into tiles. What is already there is not imported again."));
            if(!Split) Heightmap(Card("Heightmap","Makes a terrain from a heightmap of any program. It gives the same kind of grid, without roads and buildings."));
            if(Has)
            {
                Heights(Card("Heights","Changes the ground of the tiles selected on the map as one surface, so no seam appears between them. The change fades towards the tiles that are not selected. Undo works."));
                Seams(Card("Seams","Looks for neighbours whose borders do not meet, which show as cracks, and joins them. Terrains from YmirLand arrive without seams. They appear when tiles are edited one by one."));
                Textures(Card("Textures","Paints the ground with real textures by rules. Each rule says which land classes or colours, heights and slopes ask for a texture. See the result on the map before you paint."));
                if(!Split) Stream(Card("Tiles","Splits the world into one scene for each tile. Near tiles load while the game runs, with the roads and buildings on them, and far ones show as a light mesh. For terrains too large to keep in memory."));
                Report(Card("Report","Checks what usually goes wrong: size, heights, seams, textures, and roads that float or are buried."));
            }
            Map(right);
            root.Bind(me);
            // These belong to the texture set and to the world. Bind(me) looks for them in the window, finds nothing and leaves them empty.
            if(rules!=null) { options.Bind(rules); ruleList.Bind(rules); }
            if(Split) game.Bind(streamer);
            cards.schedule.Execute(()=>cards.scrollOffset=new Vector2(0,scroll)).ExecuteLater(30);
            Words();
        }

        // ---- the frame of the window

        void About(VisualElement parent)
        {
            var box=Box(parent); box.style.marginTop=8;
            box.Add(new Label("YmirLand Terrain Builder"){style={unityFontStyleAndWeight=FontStyle.Bold,fontSize=13}});
            box.Add(Note("Import a world, then shape it, texture it, and split it into tiles when it is large. Click tiles on the map to work on some of them only."));
            var grids=new ObjectField("Terrain"){objectType=typeof(TerrainGrid),allowSceneObjects=true,value=grid,tooltip="The grid of terrain tiles to work on. The object that an import adds to the scene."};
            grids.RegisterValueChangedCallback(e=>Use(e.newValue as TerrainGrid));
            box.Add(grids);
            if(world || FindObjectsByType<TerrainStreamer>(FindObjectsSortMode.None).Length>0)
            {
                var worlds=new ObjectField("World"){objectType=typeof(TerrainStreamer),allowSceneObjects=true,value=world,tooltip="A world that was split into tiles. Terrain is empty until you open it for editing."};
                worlds.RegisterValueChangedCallback(e=>Use(e.newValue as TerrainStreamer));
                box.Add(worlds);
            }
            var row=Row(box);
            var find=new ToolbarSearchField{style={flexGrow=1,flexShrink=1,width=80},tooltip="Shows only the fields with these words."};
            find.RegisterValueChangedCallback(e=>Find(e.newValue));
            row.Add(find);
            row.Add(Press("Expand All","Opens every section.",()=> { open=new List<string>{"World","Import","Heightmap","Heights","Seams","Textures","Tiles","Report"}; Rebuild(); }));
            row.Add(Press("Collapse All","Closes every section.",()=> { open.Clear(); Rebuild(); }));
            Button words=null;
            words=Press("Field Descriptions","Writes the explanation of each field under it.",()=> { describe=!describe; Words(); });
            words.name="describe";
            row.Add(words);
        }

        VisualElement Card(string title,string help)
        {
            var card=new VisualElement{style={marginLeft=6,marginRight=6,marginTop=5,borderTopLeftRadius=4,borderTopRightRadius=4,borderBottomLeftRadius=4,borderBottomRightRadius=4,backgroundColor=new Color(.5f,.5f,.5f,.1f)}};
            var body=new VisualElement{name="body",style={paddingLeft=8,paddingRight=8,paddingTop=6,paddingBottom=8}};
            var bar=new VisualElement{style={flexDirection=FlexDirection.Row,height=24,alignItems=Align.Center,borderTopLeftRadius=4,borderTopRightRadius=4}};
            var words=new HelpBox(help,HelpBoxMessageType.Info){style={display=DisplayStyle.None,marginBottom=6}};
            var name=new Label(title){style={flexGrow=1,unityTextAlign=TextAnchor.MiddleCenter,unityFontStyleAndWeight=FontStyle.Bold,marginLeft=24}};
            var ask=new Button(){text="?",tooltip=help,style={width=20,height=18}};
            void Show()
            {
                bool on=open.Contains(title);
                body.style.display=on?DisplayStyle.Flex:DisplayStyle.None;
                bar.style.backgroundColor=on?Blue:new Color(.5f,.5f,.5f,.18f);
                name.style.color=on?Color.white:new StyleColor(StyleKeyword.Null);
            }
            ask.clicked+=()=> { bool shown=words.style.display==DisplayStyle.Flex && open.Contains(title); words.style.display=shown?DisplayStyle.None:DisplayStyle.Flex; if(!open.Contains(title)) open.Add(title); Show(); };
            name.RegisterCallback<ClickEvent>(_=> { if(!open.Remove(title)) open.Add(title); Show(); });
            bar.Add(name); bar.Add(ask); card.Add(bar); card.Add(body); body.Add(words);
            Show();
            cards.Add(card);
            return body;
        }

        static VisualElement Box(VisualElement parent)
        {
            var box=new VisualElement{style={marginLeft=6,marginRight=6,paddingLeft=8,paddingRight=8,paddingTop=6,paddingBottom=6,backgroundColor=new Color(.5f,.5f,.5f,.12f),borderTopLeftRadius=4,borderTopRightRadius=4,borderBottomLeftRadius=4,borderBottomRightRadius=4}};
            parent.Add(box); return box;
        }
        static VisualElement Row(VisualElement parent) { var row=new VisualElement{style={flexDirection=FlexDirection.Row,flexWrap=Wrap.Wrap,marginTop=4,alignItems=Align.Center}}; parent.Add(row); return row; }
        static Label Note(string text) => new Label(text){style={whiteSpace=WhiteSpace.Normal,opacity=.75f,marginTop=2,marginBottom=2}};
        static Button Press(string text,string tip,Action action,bool on=true) { var b=new Button(action){text=text,tooltip=tip}; b.SetEnabled(on); return b; }

        PropertyField Field(VisualElement parent,SerializedProperty property,string label=null)
        {
            var box=new VisualElement{name="field"};
            var field=label==null?new PropertyField(property):new PropertyField(property,label);
            field.tooltip=property.tooltip;
            box.Add(field);
            if(!string.IsNullOrEmpty(property.tooltip)) box.Add(new Label(property.tooltip){name="words",style={whiteSpace=WhiteSpace.Normal,opacity=.65f,marginLeft=6,marginBottom=5,fontSize=11}});
            parent.Add(box);
            searched.Add((box,(label??property.displayName)+" "+property.tooltip));
            return field;
        }
        PropertyField Field(VisualElement parent,string name,string label=null) => Field(parent,me.FindProperty(name),label);

        /// <summary>A numbered part of a longer task. With a note it is done.</summary>
        static VisualElement Step(VisualElement parent,string number,string title,string done)
        {
            var box=new VisualElement{style={marginTop=6,paddingLeft=8,paddingRight=6,paddingTop=4,paddingBottom=5,borderLeftWidth=3,borderLeftColor=done!=null?new Color(.35f,.75f,.4f):Blue,backgroundColor=new Color(.5f,.5f,.5f,.1f)}};
            var head=new VisualElement{style={flexDirection=FlexDirection.Row}};
            head.Add(new Label($"{number}. {title}"){style={unityFontStyleAndWeight=FontStyle.Bold}});
            if(done!=null) head.Add(new Label(done){style={marginLeft=6,color=new Color(.35f,.75f,.4f)}});
            box.Add(head); parent.Add(box);
            return box;
        }

        /// <summary>One of a few, side by side, so that all are seen at once. One that cannot be chosen stays there, dimmed.</summary>
        void Pick<T>(VisualElement parent,string label,T now,(T value,string name,string tip)[] items,Action<T> set,Func<T,bool> can=null)
        {
            var box=new VisualElement{name="field"};
            var row=new VisualElement{style={flexDirection=FlexDirection.Row,marginTop=3,marginLeft=3}};
            box.Add(row);
            foreach(var (value,name,tip) in items)
            {
                var one=Press(name,tip,()=> { me.ApplyModifiedProperties(); set(value); Rebuild(); },can==null || can(value));
                one.name=label+" "+name; one.style.flexGrow=1; one.style.flexBasis=0; one.style.marginLeft=one.style.marginRight=1;
                if(Equals(now,value)) { one.style.backgroundColor=Blue; one.style.color=Color.white; }
                row.Add(one);
            }
            parent.Add(box);
            searched.Add((box,label+" "+string.Join(" ",items.Select(i=>i.name+" "+i.tip))));
        }

        /// <summary>A choice that the menu has too.</summary>
        void Set<T>(VisualElement parent,BaseField<T> field,T now,Action<T> set,string tip)
        {
            var box=new VisualElement{name="field"};
            field.tooltip=tip; field.labelElement.style.minWidth=150; field.SetValueWithoutNotify(now); field.AddToClassList(BaseField<T>.alignedFieldUssClassName);
            field.RegisterValueChangedCallback(e=> { set(e.newValue); shared=Shared; });
            box.Add(field);
            box.Add(new Label(tip){name="words",style={whiteSpace=WhiteSpace.Normal,opacity=.65f,marginLeft=6,marginBottom=5,fontSize=11}});
            parent.Add(box); searched.Add((box,field.label+" "+tip));
        }

        void Words()
        {
            rootVisualElement.Query<Label>("words").ForEach(l=>l.style.display=describe?DisplayStyle.Flex:DisplayStyle.None);
            var button=rootVisualElement.Q<Button>("describe");
            if(button!=null) button.style.backgroundColor=describe?Blue:new StyleColor(StyleKeyword.Null);
        }

        void Find(string text)
        {
            foreach(var (field,words) in searched) field.style.display=string.IsNullOrWhiteSpace(text) || words.IndexOf(text.Trim(),StringComparison.OrdinalIgnoreCase)>=0?DisplayStyle.Flex:DisplayStyle.None;
            if(string.IsNullOrWhiteSpace(text)) return;
            foreach(var (field,_) in searched.Where(s=>s.field.style.display==DisplayStyle.Flex))
                for(var up=field.parent;up!=null && up!=cards;up=up.parent) if(up.name=="body" || up.name=="details") up.style.display=DisplayStyle.Flex;
        }

        /// <summary>Runs one action, says how it ended and draws the map again.</summary>
        void Do(string done,Action action,bool redraw=true)
        {
            string said=done;
            try { me.ApplyModifiedProperties(); rules?.ApplyModifiedProperties(); action(); }
            catch(OperationCanceledException) { said="Cancelled."; }
            catch(Exception e)
            {
                said=e.Message;
                if(!(e is InvalidDataException) && !(e is IOException)) Debug.LogException(e);
                EditorUtility.DisplayDialog("YmirLand",e.Message,"OK");
            }
            finally { EditorUtility.ClearProgressBar(); }
            if(redraw) Redraw();
            if(status!=null) status.text=said;
        }

        // ---- sections

        RoadChoice RoadsWanted
        {
            get => roadsOff?RoadChoice.None:CityImporter.ArcadeRoads && CityImporter.ArcadeRoadsInstalled?RoadChoice.ArcadeRoadBuilder:RoadChoice.Simple;
            set { roadsOff=value==RoadChoice.None; if(!roadsOff && CityImporter.ArcadeRoadsInstalled) CityImporter.ArcadeRoads=value==RoadChoice.ArcadeRoadBuilder; }
        }

        /// <summary>What Import World would do with the choices of the window.</summary>
        public WorldImport.Options Wanted => new WorldImport.Options
        {
            from=found, roads=RoadsWanted, inParts=inParts && CityImporter.ArcadeDivides, buildings=buildings, split=split && !Split,
            trees=new CityImporter.TreePalette{fallback=anyTree,broadleaved=broadleaved,needleleaved=needleleaved,palm=palm},
            streaming=new Streaming.Options{loadDistance=loadDistance,farDetail=farDetail,keepSplines=keepSplines}
        };

        /// <summary>Reads an export and shows what is in it.</summary>
        public void Export(string terrain,string city=null) { found=WorldImport.Look(terrain,city); Rebuild(); }
        /// <summary>The choices that the menu does not have.</summary>
        public void Want(RoadChoice roads,BuildingChoice walls,bool tiles) { RoadsWanted=roads; buildings=walls; split=tiles; Rebuild(); }

        /// <summary>The choices shared with the menu. When one changes there, the window follows.</summary>
        static string Shared => $"{CityImporter.ArcadeRoads} {CityImporter.ArcadePaths} {CityImporter.ArcadeStreets} {CityImporter.ArcadeLook} {CityImporter.LevelRoads} {CityImporter.Colliders} {CityImporter.PitchedRoofs} {CityImporter.LitWindows} {CityImporter.FullFacades}";

        void Import(VisualElement body)
        {
            shared=Shared;
            body.schedule.Execute(()=> { if(Shared!=shared) Rebuild(); }).Every(500);

            var row=Row(body); row.style.marginTop=0;
            row.Add(Press("Choose Export...","The terrain.json in the unity folder of an export. The roads and buildings of the same export are found by themselves.",()=>
            {
                string path=EditorUtility.OpenFilePanel("Select unity/terrain.json","","json");
                if(path!="") Do("",()=>found=WorldImport.Look(path));
            }));
            if(!found.Found)
            {
                body.Add(Note("Choose the terrain.json in the unity folder of an export of YmirLand."));
                return;
            }
            row.Add(new Label(Short(found.terrain)){tooltip=found.terrain,style={flexShrink=1,marginLeft=4,opacity=.8f}});
            bool here=found.Is(grid), arcade=RoadsWanted==RoadChoice.ArcadeRoadBuilder;
            float km=found.Side/1000;

            var step=Step(body,"1","Terrain",here?"In the scene.":null);
            step.Add(Note($"{found.columns} x {found.rows} tiles of {found.resolution} samples, {km:0.#} x {km:0.#} km."));
            if(found.city=="")
            {
                bool may=!string.IsNullOrEmpty(found.frameId);
                body.Add(new HelpBox(may?"No city.json of this area was found beside the terrain, so there are no roads or buildings to import.":"An invented terrain has no roads or buildings to import.",HelpBoxMessageType.Info));
                if(may) Row(body).Add(Press("Choose city.json...","The roads and buildings of the same area.",()=>
                {
                    string path=EditorUtility.OpenFilePanel("Select city.json","","json");
                    if(path!="") Do("",()=>found=WorldImport.Look(found.terrain,path));
                }));
            }
            else
            {
                Roads(Step(body,"2","Roads",here && WorldImport.HasRoads(grid)?"In the scene.":null),here && WorldImport.HasRoads(grid),arcade);
                Buildings(Step(body,"3","Buildings",here && WorldImport.HasBuildings(grid)?"In the scene.":null),here && WorldImport.HasBuildings(grid));
                Trees(Step(body,"4","Trees",here && WorldImport.HasTrees(grid)?"In the scene.":null),here && WorldImport.HasTrees(grid));
            }
            step=Step(body,found.city==""?"2":"5","When it ends",null);
            if(Split) step.Add(Note("This world is split already. Update Tiles brings what you import here into its tiles."));
            else Pick(step,"World",split,new[]{(false,"One Scene","Everything stays in this scene. Simple, and right for a terrain that fits in memory."),(true,"Split into Tiles",me.FindProperty("split").tooltip)},v=>split=v);
            if(split && !Split)
            {
                Field(step,"loadDistance"); Field(step,"farDetail");
                if(!arcade) Field(step,"keepSplines");
            }

            var wanted=Wanted;
            var stages=WorldImport.Stages(wanted,grid);
            row=Row(body); row.style.marginTop=8;
            var go=Press(here?"Import What Is Missing":"Import World",here?"Adds what is chosen above and is not in the scene yet.":"Imports everything chosen above, in this order.",ImportAll,stages.Length>0);
            go.name="import world"; go.style.height=26; go.style.unityFontStyleAndWeight=FontStyle.Bold;
            row.Add(go);
            row.Add(new Label(stages.Length==0?"Everything chosen is in the scene.":$"About {ImportJob.Text(ImportJob.Estimate(stages))} on this computer."){style={marginLeft=6,opacity=.8f}});
        }

        static string Short(string path)
        {
            var parts=path.Replace('\\','/').Split('/');
            return parts.Length<=3?path:".../"+string.Join("/",parts.Skip(parts.Length-3));
        }

        void Roads(VisualElement step,bool here,bool arcade)
        {
            if(here) return;
            if(!found.surfaceRoads) { step.Add(Note("This map has no roads.")); return; }
            step.Add(Note($"{found.roads:N0} roads, {found.roadLength/1000:N0} km."));
            bool installed=CityImporter.ArcadeRoadsInstalled;
            string missing="Arcade Road Builder is a separate asset, and it is not in this project. With it, roads get lanes, intersections, sidewalks and bridges, and can be edited.";
            Pick(step,"Roads",RoadsWanted,new[]{
                (RoadChoice.ArcadeRoadBuilder,"Arcade Road Builder",installed?"Lanes, intersections, sidewalks and bridges, which you can edit.":missing),
                (RoadChoice.Simple,"Simple","Plain road meshes of this package, over the ground."),
                (RoadChoice.None,"None","No roads.")},v=>RoadsWanted=v,v=>installed || v!=RoadChoice.ArcadeRoadBuilder);
            if(!installed) step.Add(Note(missing));
            if(arcade)
            {
                Set(step,new Toggle("Footways and Paths"),CityImporter.ArcadePaths,v=>CityImporter.ArcadePaths=v,"Also builds the footways, paths and steps of the map.");
                if(CityImporter.ArcadeDresses)
                {
                    Set(step,new Toggle("Sidewalks and Objects"),CityImporter.ArcadeStreets,v=>CityImporter.ArcadeStreets=v,"Sidewalks, lamps, benches, litter bins, traffic lights and signs.");
                    Set(step,new EnumField("Street Look",CityImporter.ArcadeLook),CityImporter.ArcadeLook,v=> { CityImporter.ArcadeLook=(CityImporter.StreetLook)v; rootVisualElement.schedule.Execute(Rebuild); },"Pavement marks, traffic lights and the side to drive on. Automatic reads the country from the map.");
                    if(CityImporter.ArcadeLook==CityImporter.StreetLook.Automatic) step.Add(Note("Automatic gives this map: "+(found.placed?ObjectNames.NicifyVariableName(CityImporter.LookOf(found.latitude,found.longitude).ToString()):"Plain")+"."));
                }
                else step.Add(Note("Sidewalks, street objects and looks of countries need a newer version of Arcade Road Builder."));
                if(CityImporter.ArcadeDivides) Field(step,"inParts");
                if(split && !CityImporter.ArcadeSplits) step.Add(new HelpBox(Streaming.NeedsNewer,HelpBoxMessageType.Warning));
            }
            else Set(step,new Toggle("Level the Ground"),CityImporter.LevelRoads,v=>CityImporter.LevelRoads=v,"Makes the ground flat across the streets and smooth along them, before the first layer comes. Trails keep the measured relief.");
            if(found.Is(grid) && (WorldImport.HasBuildings(grid) || WorldImport.HasTrees(grid)) && RoadsWanted!=RoadChoice.None)
                step.Add(new HelpBox("Roads shape the ground, and the buildings and trees already here stay at the old height. Delete them first and import them again after the roads.",HelpBoxMessageType.Warning));
        }

        void Buildings(VisualElement step,bool here)
        {
            if(here) return;
            if(found.buildings==0) { step.Add(Note("This map has no buildings.")); return; }
            step.Add(Note($"{found.buildings:N0} buildings."));
            Pick(step,"Buildings",buildings,new[]{
                (BuildingChoice.Simple,"Simple","The plain mass of each building. Light, for large areas."),
                (BuildingChoice.Modular,"Modular","Walls with windows, doors and roofs. For a district, not for a whole region."),
                (BuildingChoice.None,"None","No buildings.")},v=>buildings=v);
            if(buildings==BuildingChoice.None) return;
            Set(step,new EnumField("Colliders",CityImporter.Colliders),CityImporter.Colliders,v=>CityImporter.Colliders=(BuildingColliders)v,"None: buildings are only drawn. Near Players: solid only around the players, which costs little. Everywhere: always solid.");
            if(buildings!=BuildingChoice.Modular) return;
            Set(step,new Toggle("Pitched Roofs"),CityImporter.PitchedRoofs,v=>CityImporter.PitchedRoofs=v,"Draws a gabled roof on houses whose roof the map does not describe. For suburbs and villages.");
            Set(step,new Toggle("Full Facade Detail"),CityImporter.FullFacades,v=>CityImporter.FullFacades=v,"Window frames and sills on every storey. Off keeps them near the street, which is much lighter.");
            Set(step,new Slider("Lit Windows",0,1){showInputField=true},CityImporter.LitWindows,v=>CityImporter.LitWindows=v,"Share of the windows with light inside, for the night. 0 turns them off.");
        }

        void Trees(VisualElement step,bool here)
        {
            if(here) return;
            if(found.trees==0) { step.Add(Note("This map has no single trees.")); return; }
            step.Add(Note($"{found.trees:N0} trees. Choose a model to plant them, or leave all empty for none."));
            Field(step,"anyTree"); Field(step,"broadleaved"); Field(step,"needleleaved"); Field(step,"palm");
            foreach(string name in new[]{"anyTree","broadleaved","needleleaved","palm"})
            {   // The button knows whether there is something to do.
                var before=me.FindProperty(name).objectReferenceValue;
                step.TrackPropertyValue(me.FindProperty(name),p=> { if(p.objectReferenceValue!=before) { before=p.objectReferenceValue; rootVisualElement.schedule.Execute(Rebuild); } });
            }
        }

        void ImportAll()
        {
            var wanted=Wanted;
            if(wanted.split)
            {
                var scene=found.Is(grid)?grid.gameObject.scene:EditorSceneManager.GetActiveScene();
                if(string.IsNullOrEmpty(scene.path) && !Application.isBatchMode && !EditorSceneManager.SaveScene(scene)) { status.text="Save the scene first. The tiles go to a folder beside it."; return; }
            }
            if(!ImportJob.Agreed(found.Is(grid)?"Import what is missing?":"Import this world?",WorldImport.Stages(wanted,grid))) return;
            var result=new WorldImport.Result(); bool same=found.Is(grid);
            Do("",()=>
            {
                try { WorldImport.Run(wanted,result,same?grid:null); }
                finally
                {
                    if(result.world) { grid=null; world=result.world; chosen.Clear(); Selection.activeGameObject=result.world.gameObject; }
                    else if(result.grid && !same) { grid=result.grid; chosen.Clear(); Selection.activeGameObject=grid.gameObject; }
                    if(!same && SceneView.lastActiveSceneView && Selection.activeGameObject) SceneView.lastActiveSceneView.FrameSelected();
                }
            });
            string all=string.Join(", ",result.made);
            if(status.text!="") { if(result.made.Count>0) status.text+=" Finished and in the scene: "+all+"."; }
            else if(result.roadsInParts) status.text="The roads go on in the Import Map window of Arcade Road Builder. When they are ready, come back and press Import What Is Missing for the rest.";
            else status.text="Imported: "+all+"."+(result.world?" Press Play to see the tiles load around the camera.":"");
        }

        void Heightmap(VisualElement body)
        {
            foreach(string name in new[]{"width","lowest","highest","meters","tiles","samples","bigEndian","southFirst"}) Field(body,"heightmap."+name);
            Field(body,"heightmap.picture","Picture (path)");
            var second=Row(body);
            second.Add(Press("Choose Picture...","A PNG or JPEG to lay over the ground.",()=> { string p=EditorUtility.OpenFilePanel("Select a picture","","png,jpg,jpeg"); if(p!="") { heightmap.picture=p; Rebuild(); } }));
            second.Add(Press("Import Heightmap...","RAW or R16 with 16 bits, PNG, TIFF or EXR.",()=>
            {
                string path=EditorUtility.OpenFilePanel("Select a heightmap","","r16,raw,png,tif,tiff,exr");
                if(path!="") Do("Heightmap imported.",()=>Made(HeightmapImporter.Import(path,heightmap)));
            }));
        }

        void Made(TerrainGrid made)
        {
            Undo.RegisterCreatedObjectUndo(made.gameObject,"Import terrain");
            grid=made; chosen.Clear();
            Selection.activeGameObject=made.gameObject;
            if(SceneView.lastActiveSceneView) SceneView.lastActiveSceneView.FrameSelected();
        }

        ICollection<int> Chosen => chosen.Count>0?chosen:Enumerable.Range(0,Columns*Rows).ToList();

        void Heights(VisualElement body)
        {
            var range=GridHeights.Extremes(grid);
            body.Add(Note($"The ground goes from {range.x:0.0} to {range.y:0.0} m. Without a selection, a tool works on all tiles."));
            if(CityImporter.ArcadeShapes(grid)) body.Add(new HelpBox("A road network of Arcade Road Builder shapes this terrain. Change the ground first, then import the roads.",HelpBoxMessageType.Warning));
            Field(body,"tool");
            var options=new Dictionary<string,HeightTool[]>{
                {"move",new[]{HeightTool.Move}},{"times",new[]{HeightTool.Scale}},{"around",new[]{HeightTool.Scale}},{"level",new[]{HeightTool.Flatten}},{"radius",new[]{HeightTool.Smooth}},
                {"share",new[]{HeightTool.Flatten,HeightTool.Smooth}},{"fade",(HeightTool[])Enum.GetValues(typeof(HeightTool))}};
            var fields=options.ToDictionary(o=>o.Key,o=>Field(body,o.Key));
            var apply=Press("Apply","",()=>Do("Ground changed.",Apply),!CityImporter.ArcadeShapes(grid));
            void Fit()
            {
                foreach(var o in options) fields[o.Key].parent.style.display=o.Value.Contains(tool)?DisplayStyle.Flex:DisplayStyle.None;
                apply.text=tool==HeightTool.Replace?"Choose Heightmap...":"Apply";
                apply.tooltip=tool==HeightTool.Replace?"Lays a heightmap over the rectangle of the selected tiles. The range of its heights comes from the Heightmap section.":"Changes the selected tiles.";
            }
            body.TrackPropertyValue(me.FindProperty("tool"),_=>Fit());
            Row(body).Add(apply);
            Fit();
        }

        void Apply()
        {
            var tiles=Chosen;
            switch(tool)
            {
                case HeightTool.Move: GridHeights.Move(grid,tiles,move,fade); break;
                case HeightTool.Scale: GridHeights.Scale(grid,tiles,times,around,fade); break;
                case HeightTool.Flatten: GridHeights.Flatten(grid,tiles,level,share,fade); break;
                case HeightTool.Smooth: GridHeights.Smooth(grid,tiles,radius,share,fade); break;
                default:
                    string path=EditorUtility.OpenFilePanel("Select a heightmap","","r16,raw,png,tif,tiff,exr");
                    if(path=="") throw new OperationCanceledException();
                    GridHeights.Replace(grid,tiles,HeightmapImporter.Meters(HeightmapImporter.Read(path,heightmap.bigEndian,heightmap.southFirst),heightmap),fade);
                    break;
            }
        }

        void Seams(VisualElement body)
        {
            Field(body,"weldFade","Fade");
            var row=Row(body);
            row.Add(Press("Check","Measures every border.",()=> { var s=GridHeights.Check(grid); status.text=s.worst<=0?$"All {s.borders} borders meet.":$"{s.open} of {s.borders} borders do not meet, by up to {s.worst:0.###} m."; }));
            row.Add(Press("Weld Seams","Joins the borders of all tiles, heights and paint. Tiles that already meet do not change.",()=>
            {
                int n=0; Do("",()=>n=GridHeights.Weld(grid,weldFade)); status.text=n==0?"All borders already met.":$"{n} tiles changed.";
            },!CityImporter.ArcadeShapes(grid)));
        }

        void Textures(VisualElement body)
        {
            var land=LandMap.Of(grid);
            if(!land) body.Add(new HelpBox("This terrain has no land classes, so the rules read the colours of the picture. An export with land classes tells water, sand, forest and town apart, also where their colours look alike.",HelpBoxMessageType.Info));
            options=new VisualElement(); body.Add(options);
            foreach(string name in land?new[]{"source","picture","spacing","border","ragged","pictureFar","pictureNear","pictureFrom","pictureTo","showRelief"}:new[]{"picture","spacing","border","ragged","pictureFar","pictureNear","pictureFrom","pictureTo","showRelief"}) Field(options,rules.FindProperty(name));
            if(!Ground.ShaderFits) body.Add(new HelpBox("Turning pieces and relief need the shader of the package, which runs on the Built-in pipeline and on URP and HDRP 17 or later.",HelpBoxMessageType.Warning));
            body.Add(new Label("Rules"){style={unityFontStyleAndWeight=FontStyle.Bold,marginTop=6}});
            body.Add(Note("The first eight that are on draw in one pass. HDRP shows eight at most."));
            ruleList=new VisualElement(); body.Add(ruleList);
            for(int i=0;i<set.rules.Count;i++) RuleRow(i,land);
            var row=Row(body);
            row.Add(Press("Add Rule","",()=> { Undo.RecordObject(set,"Add rule"); set.rules.Add(new GroundSet.Rule{builtIn="grass"}); EditorUtility.SetDirty(set); Rebuild(); }));
            row.Add(Press("Package Rules","Puts back the rules that come with the package.",()=>
            {
                Undo.RecordObject(set,"Package rules");
                var fresh=GroundSet.Natural(); set.rules=fresh.rules; DestroyImmediate(fresh); EditorUtility.SetDirty(set); Redraw();
            }));
            row.Add(Press("Copy From...","Takes the rules of another terrain or of a Ground Texture Set.",()=>
            {
                string path=EditorUtility.OpenFilePanel("Select a Ground Texture Set",Application.dataPath,"asset");
                if(path=="") return;
                var other=AssetDatabase.LoadAssetAtPath<GroundSet>(FileUtil.GetProjectRelativePath(path));
                if(!other) { status.text="That asset is not a Ground Texture Set."; return; }
                Undo.RecordObject(set,"Copy rules");
                string name=set.name; EditorUtility.CopySerialized(other,set); set.name=name; EditorUtility.SetDirty(set); Redraw();
            }));
            Field(body,"keepHandWork");
            row=Row(body);
            row.Add(Press("Preview on Map","Shows on the map what the rules would paint, without touching the terrain.",()=> { rules.ApplyModifiedProperties(); view=GroundPainter.View.Result; Redraw(); }));
            row.Add(Press("Paint Selected","Paints only the tiles selected on the map.",()=>Paint(chosen.ToList()),chosen.Count>0)); row.Children().Last().name="paint selected";
            row.Add(Press("Paint All","Paints every tile.",()=>Paint(null)));
            row.Add(Press("Only the Look","Applies the picture far away, the relief and the repeat without painting again.",()=>Do("The look is up to date.",()=>GroundPainter.Dress(grid,set))));
            row.Add(Press("Back to the Picture","Takes the textures away and shows the picture of the map again.",()=>Do("The picture is back.",()=>Ground.Restore(grid))));
            rootVisualElement.schedule.Execute(()=> { if(rules!=null && set) rules.Update(); }).Every(500);
        }

        void Paint(ICollection<int> tiles)
        {
            float kept=0;
            Do("",()=>kept=GroundPainter.Paint(grid,set,tiles,keepHandWork));
            if(status.text=="") status.text=kept>0?$"Painted. {kept*100:0.0}% stays as you painted it by hand.":"Painted.";
        }

        void RuleRow(int index,LandMap land)
        {
            var rule=set.rules[index]; var property=rules.FindProperty("rules").GetArrayElementAtIndex(index);
            var box=new VisualElement{style={marginTop=3,paddingLeft=4,paddingRight=4,paddingTop=2,paddingBottom=2,backgroundColor=new Color(.5f,.5f,.5f,.12f),borderLeftWidth=4,borderLeftColor=rule.colour}};
            var row=new VisualElement{style={flexDirection=FlexDirection.Row,alignItems=Align.Center}};
            var details=new VisualElement{name="details",style={display=open.Contains("rule"+index)?DisplayStyle.Flex:DisplayStyle.None,marginLeft=4,marginTop=4}};
            var on=new Toggle{tooltip="Paint this one. Off keeps the rule for later."}; on.BindProperty(property.FindPropertyRelative("on"));
            var picture=new Image{image=Thumb(rule),scaleMode=ScaleMode.ScaleAndCrop,style={width=30,height=30,marginLeft=4,marginRight=6}};
            var name=new TextField{style={flexGrow=1,flexShrink=1,width=60}}; name.BindProperty(property.FindPropertyRelative("name"));
            var layer=new ObjectField{objectType=typeof(TerrainLayer),style={flexGrow=1,flexShrink=1,width=90},tooltip="Your own Terrain Layer. Empty uses the texture of the package."}; layer.BindProperty(property.FindPropertyRelative("layer"));
            layer.RegisterValueChangedCallback(_=>picture.schedule.Execute(()=>picture.image=Thumb(rule)).ExecuteLater(50));
            void Order(int by) { int to=index+by; if(to<0 || to>=set.rules.Count) return; Undo.RecordObject(set,"Order rules"); set.rules.RemoveAt(index); set.rules.Insert(to,rule); EditorUtility.SetDirty(set); Rebuild(); }
            var more=Press("...","Opens the details of this rule.",()=>
            {
                string key="rule"+index; bool shown=open.Remove(key); if(!shown) open.Add(key);
                details.style.display=shown?DisplayStyle.None:DisplayStyle.Flex;
            });
            row.Add(on); row.Add(picture); row.Add(name); row.Add(layer); row.Add(more);
            box.Add(row); box.Add(details);

            var built=Ground.BuiltIns.ToList();
            var from=new PopupField<string>("Package texture",built,Mathf.Max(0,built.IndexOf(rule.builtIn))){tooltip=property.FindPropertyRelative("builtIn").tooltip};
            from.RegisterValueChangedCallback(e=> { Undo.RecordObject(set,"Package texture"); rule.builtIn=e.newValue; EditorUtility.SetDirty(set); picture.image=Thumb(rule); });
            details.Add(from);
            if(land)
            {
                details.Add(new Label("Land classes"){tooltip=property.FindPropertyRelative("classes").tooltip,style={marginLeft=3}});
                var chips=new VisualElement{style={flexDirection=FlexDirection.Row,flexWrap=Wrap.Wrap}};
                foreach(var c in land.classes)
                {
                    Button chip=null;
                    void Tint() { bool yes=rule.Has(c.id); chip.style.opacity=yes?1:.45f; chip.style.borderBottomColor=yes?(Color)c.color:Color.clear; }
                    chip=Press(c.name,$"{c.percent:0.#}% of this terrain.",()=> { Undo.RecordObject(set,"Land classes"); rule.classes^=1<<c.id; EditorUtility.SetDirty(set); Tint(); });
                    chip.style.borderBottomWidth=3; Tint(); chips.Add(chip);
                }
                details.Add(chips);
            }
            foreach(string n in new[]{"colour","tolerance","onTop","strength","breakRepeat","relief"}) Field(details,property.FindPropertyRelative(n));
            foreach(var (a,b,label,tip) in new[]{("lowest","highest","Heights (m)","Heights in meters above the sea where it may appear."),("gentlest","steepest","Slopes (degrees)","Slopes in degrees where it may appear. 0 is flat, 90 a wall.")})
            {
                var pair=new VisualElement{name="field",style={flexDirection=FlexDirection.Row},tooltip=tip};
                pair.Add(new Label(label){style={width=120,marginLeft=3,unityTextAlign=TextAnchor.MiddleLeft}});
                foreach(string n in new[]{a,b}) { var f=new FloatField{style={flexGrow=1,flexShrink=1,width=50}}; f.BindProperty(property.FindPropertyRelative(n)); pair.Add(f); }
                details.Add(pair); searched.Add((pair,label+" "+tip));
                details.Add(new Label(tip){name="words",style={whiteSpace=WhiteSpace.Normal,opacity=.65f,marginLeft=6,marginBottom=5,fontSize=11}});
            }
            var last=Row(details);
            last.Add(Press("Move Up","",()=>Order(-1),index>0)); last.Add(Press("Move Down","",()=>Order(1),index<set.rules.Count-1));
            last.Add(Press("Remove","Takes the rule out. The terrain keeps its paint until you paint again.",()=> { Undo.RecordObject(set,"Remove rule"); set.rules.RemoveAt(index); EditorUtility.SetDirty(set); Rebuild(); }));
            ruleList.Add(box);
        }

        static Texture Thumb(GroundSet.Rule rule) => rule.layer?rule.layer.diffuseTexture:AssetDatabase.LoadAssetAtPath<Texture2D>(Places.Package+"Ground/"+rule.builtIn+"_color.jpg");

        /// <summary>The two sides of a split world, and the way between them.</summary>
        void World(VisualElement body)
        {
            bool open=grid, can=StreamedWorld.CanEdit(world); var some=Some;
            var said=new Label{name="world state",style={whiteSpace=WhiteSpace.Normal,unityFontStyleAndWeight=FontStyle.Bold}}; body.Add(said);
            var more=Note(""); body.Add(more);
            var row=Row(body);
            var edit=Press("Edit Whole World","Opens the terrain, the roads and everything on them in this scene. The light meshes are hidden meanwhile.",()=>Do("The whole world is open. Change it, and choose Update Tiles.",()=>grid=StreamedWorld.Edit(world)),!Has && can);
            var part=Press("Edit Selected Tiles","Opens only the tiles that are selected on the map, with what stands on them. The others stay closed, so a large world opens fast and takes little memory. Roads of Arcade Road Builder in parts open with them, and so do the other tiles under those roads.",()=>
                Do("The tiles are open. Change them, and choose Update Tiles.",()=>grid=StreamedWorld.Edit(world,chosen.ToArray())),false);
            part.name="edit selected";
            var update=Press("Update Tiles",open?"Saves your changes, makes the tiles that they reach again, and closes the editable world.":"Makes the tiles that are older than the editable world again. When none is, it makes all of them.",()=>
            {
                int due=Streaming.Due(world).Count;
                if(!ImportJob.Agreed(due==world.tiles.Length?$"Make the {due} tiles of this world again?":$"Make {due} of the {world.tiles.Length} tiles again?","Update",Streaming.Stages(world))) return;
                Do("The tiles are up to date. Press Play to see them load around the camera.",()=>StreamedWorld.Update(world));
            },can);
            var close=Press("Close Without Updating","Puts the editable world away. The tiles stay as they are until you update them.",()=> { bool gone=true; Do("",()=>gone=StreamedWorld.Close(world)); status.text=gone?"Closed. The tiles were not changed.":""; },open);
            row.Add(edit); row.Add(part); row.Add(update); if(open) row.Add(close);
            reach=Note(""); reach.name="reach"; body.Add(reach);
            if(some.Length>0) body.Add(Note("Work on these tiles with the brushes of Unity, move and add objects, and edit the roads that are open. Heights, seams, textures by rules and imports work on the whole ground: open the whole world for them."+(CityImporter.ArcadeParts(world.gameObject.scene).Length>0?" Where a road goes on in a part that is closed, leave its last point in place.":"")));
            void Tell()
            {
                if(!world) return;
                var state=StreamedWorld.State(world); bool unsaved=StreamedWorld.Unsaved(world); var behind=StreamedWorld.Behind(world);
                said.text=some.Length>0?$"{some.Length} of {world.tiles.Length} tiles open for editing":open?"Open for editing":$"Split into {world.tiles.Length} tiles";
                more.text=!can?"The scene to edit this world is missing, so its tiles cannot be made again.":
                    unsaved?"There are changes that are not saved. Update Tiles saves them and brings them into the tiles.":
                    state==TilesAre.Older?(behind.Count<world.tiles.Length?$"{behind.Count} of the tiles are":"The tiles are")+" older than the editable world. Choose Update Tiles to bring your changes into them.":
                    state==TilesAre.Unknown?"Another version made these tiles, so there is no telling whether they are up to date. Update Tiles once to know from then on.":
                    "The tiles are up to date.";
                more.style.color=can && state==TilesAre.Current?new Color(.35f,.75f,.4f):new Color(.95f,.6f,.2f); more.style.opacity=1;
                var next=open || state!=TilesAre.Current?update:chosen.Count>0 && part.enabledSelf?part:edit;
                foreach(var b in new[]{edit,part,update}) { b.style.backgroundColor=b==next && b.enabledSelf?Blue:new StyleColor(StyleKeyword.Null); b.style.color=b==next && b.enabledSelf?Color.white:new StyleColor(StyleKeyword.Null); }
                if(map!=null && !Has) for(int i=0;i<world.tiles.Length;i++)
                    if(map.Q("tile"+i) is VisualElement tile) tile.style.backgroundColor=some.Contains(i)?new Color(.3f,.85f,.45f,.45f):behind!=null && behind.Contains(i)?new Color(.95f,.6f,.2f,.45f):Color.clear;
            }
            told=Tell;
            body.schedule.Execute(Tell).Every(2000);
            if(Has && CityImporter.ArcadeParts(world.gameObject.scene) is var parts && parts.Length>0)
                body.Add(Note($"The roads are in {parts.Length} parts of Arcade Road Builder. Open the ones you want to edit in its Import Map window."));
            streamer=new SerializedObject(world); game=new VisualElement(); body.Add(game);
            foreach(string name in new[]{"loadDistance","solidDistance"}) Field(game,streamer.FindProperty(name));
            Distances(game);
            if(grid) Outside(body);
        }

        /// <summary>A field for each folder of the world: how far its things are shown.</summary>
        void Distances(VisualElement body)
        {
            if(world.groups.Length==0) { if(StreamedWorld.CanEdit(world)) body.Add(Note("After the next Update Tiles, each folder of the world can have a distance of its own here.")); return; }
            const string tip="Metres around the camera and the players where these things are shown. 0 shows them as far as tiles are loaded. Small things need less than large ones, and each one that is not shown saves time. It works at once, without updating the tiles.";
            body.Add(new Label("Shown up to (metres, 0 = as far as tiles load)"){tooltip=tip,style={unityFontStyleAndWeight=FontStyle.Bold,marginTop=6}});
            foreach(var group in world.groups)
            {
                var field=new FloatField(Plain(group.name)){name="distance "+group.name,isDelayed=true};
                Set(body,field,group.distance,v=> { Undo.RecordObject(world,"Distance of a group"); world.SetDistance(group.name,v); field.SetValueWithoutNotify(Mathf.Max(0,v)); EditorUtility.SetDirty(world); UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(world.gameObject.scene); },tip);
            }
        }

        static string Plain(string group) => group=="YmirLand City"?"Buildings":group=="YmirLand Roads" || group=="Arcade Roads"?"Roads":group=="YmirLand Vegetation"?"Trees":group;

        /// <summary>What stands on the terrain without being part of it, to bring in, and what is too large for one tile.</summary>
        void Outside(VisualElement body)
        {
            var found=WorldOutside.Of(grid); var large=WorldOutside.Large(grid);
            if(found.Count>0)
            {
                var box=new VisualElement{name="outside",style={marginTop=6,paddingLeft=8,paddingRight=6,paddingTop=4,paddingBottom=5,borderLeftWidth=3,borderLeftColor=new Color(.95f,.6f,.2f),backgroundColor=new Color(.5f,.5f,.5f,.1f)}}; body.Add(box);
                box.Add(Note($"{found.Count} {(found.Count==1?"object stands":"objects stand")} on this terrain without being part of it. Outside, objects stay loaded all the time, also when their ground is not. Inside, they come and go with their tile."));
                var wanted=new HashSet<GameObject>(found);
                foreach(var item in found.Take(12))
                {
                    var on=new Toggle{text=item.name,value=true}; on.RegisterValueChangedCallback(e=> { if(e.newValue) wanted.Add(item); else wanted.Remove(item); }); box.Add(on);
                }
                if(found.Count>12) box.Add(Note($"and {found.Count-12} more"));
                Row(box).Add(Press("Bring In","Puts the marked objects under the terrain. They stay where they are. Undo works.",()=>Do("They are part of the world now.",()=>WorldOutside.Bring(grid,wanted))));
            }
            if(large.Count>0)
                body.Add(Note($"{(large.Count==1?"1 thing is":large.Count+" things are")} larger than a tile and stay in one piece: {string.Join(", ",large.Take(4).Select(l=>$"{l.item.name} ({l.size:0} m)"))}{(large.Count>4?" and more":"")}. Each loads with the tile below its middle."));
        }

        void Stream(VisualElement body)
        {
            bool blocked=CityImporter.ArcadeShapes(grid) && !CityImporter.ArcadeSplits;
            if(blocked) body.Add(new HelpBox(Streaming.NeedsNewer,HelpBoxMessageType.Warning));
            Field(body,"loadDistance"); Field(body,"farDetail"); Field(body,"keepSplines");
            Outside(body);
            Row(body).Add(Press("Split World into Tiles","Makes a scene for each tile and a TerrainStreamer in this scene. The world moves to a scene of its own, where you can edit it and update the tiles.",()=>
            {
                if(!EditorUtility.DisplayDialog("YmirLand",$"Split the world into {grid.tiles.Length} tiles that load by distance? It moves to its own scene, where you can still edit it.","Split","Cancel")) return;
                Do("Split. Press Play to see the tiles load around the camera.",()=>
                {
                    var made=Streaming.Build(grid,new Streaming.Options{loadDistance=loadDistance,farDetail=farDetail,keepSplines=keepSplines});
                    grid=null; chosen.Clear(); world=made; if(made) Selection.activeGameObject=made.gameObject;
                });
            },!blocked));
        }

        void Report(VisualElement body)
        {
            report=new VisualElement();
            Row(body).Add(Press("Check Terrain","Takes some seconds on a large terrain.",()=>
            {
                report.Clear();
                foreach(var line in GridReport.Of(grid))
                {
                    var row=new VisualElement{style={flexDirection=FlexDirection.Row,marginTop=2}};
                    row.Add(new Label(line.good?"OK":"Look"){style={width=36,color=line.good?new Color(.35f,.75f,.4f):new Color(.95f,.6f,.2f),unityFontStyleAndWeight=FontStyle.Bold}});
                    row.Add(new Label(line.name){style={width=100}});
                    row.Add(new Label(line.value+(line.good || line.help==""?"":". "+line.help)){style={flexGrow=1,flexShrink=1,whiteSpace=WhiteSpace.Normal}});
                    report.Add(row);
                }
            }));
            body.Add(report);
        }

        // ---- the map

        void Map(VisualElement parent)
        {
            if(!Has && !Split)
            {
                parent.Add(new Label("Import a terrain, or choose one that is in the scene."){style={flexGrow=1,unityTextAlign=TextAnchor.MiddleCenter,whiteSpace=WhiteSpace.Normal,opacity=.7f}});
                parent.Add(status=new Label());
                return;
            }
            var bar=Row(parent); bar.style.marginTop=0;
            var views=new EnumField(view){style={width=110},tooltip="What the map shows. Picture: the map from above. Classes: the land classes. Result: what the texture rules would paint. Height and Slope: the ground itself."};
            views.RegisterValueChangedCallback(e=> { view=(GroundPainter.View)e.newValue; Redraw(); });
            if(Has) bar.Add(views);
            bar.Add(Press("All","Selects every tile.",()=>Choose(Enumerable.Range(0,Columns*Rows))));
            bar.Add(Press("None","Clears the selection.",()=>Choose(new int[0])));
            bar.Add(Press("Find in Scene","Moves the scene view to the selected tiles.",()=>
            {
                Selection.objects=Chosen.Select(i=>(UnityEngine.Object)(grid && grid.tiles[i]?grid.tiles[i].gameObject:world.tiles[i].far?world.tiles[i].far.gameObject:world.gameObject)).Distinct().ToArray();
                if(SceneView.lastActiveSceneView) SceneView.lastActiveSceneView.FrameSelected();
            }));
            bar.Add(chosenText=new Label{style={marginLeft=6,opacity=.8f}});
            var frame=new VisualElement{style={flexGrow=1,flexShrink=1,marginTop=6,alignItems=Align.Center,justifyContent=Justify.Center}};
            map=new VisualElement{style={flexShrink=0}};
            frame.Add(map); parent.Add(frame);
            if(!Has)
            {   // The picture of the horizon is the map from above.
                map.style.backgroundImage=AssetDatabase.LoadAssetAtPath<Texture2D>(world.folder+"/Horizon.png"); map.style.backgroundSize=new BackgroundSize(BackgroundSizeType.Cover);
            }
            for(int row=0;row<Rows;row++)
            {
                var line=new VisualElement{style={flexDirection=FlexDirection.Row,flexGrow=1,flexBasis=0}};
                map.Add(line);
                for(int x=0;x<Columns;x++)
                {
                    int i=row*Columns+x;
                    string range="";
                    if(Has) { var b=grid.tiles[i].terrainData.bounds; float low=grid.tiles[i].transform.position.y; range=$" {low+b.min.y:0} to {low+b.max.y:0} m"; }
                    var tile=new VisualElement{name="tile"+i,tooltip=$"Column {x}, row {row}.{range}",style={flexGrow=1,flexBasis=0,backgroundColor=Has?new Color(.15f,.16f,.18f):Color.clear}};
                    tile.RegisterCallback<PointerDownEvent>(e=>Pick(i,e.shiftKey,e.actionKey));
                    line.Add(tile);
                }
            }
            frame.RegisterCallback<GeometryChangedEvent>(e=>
            {
                float side=Mathf.Min(e.newRect.width/Columns,e.newRect.height/Rows);
                map.style.width=side*Columns; map.style.height=side*Rows;
            });
            legend=Row(parent); if(Has) Legend();
            parent.Add(new Label("Click selects a tile, Ctrl or Cmd adds or removes one, Shift takes the rectangle up to it. North is up."){style={opacity=.6f,whiteSpace=WhiteSpace.Normal,fontSize=11,marginTop=3}});
            parent.Add(status=new Label{style={whiteSpace=WhiteSpace.Normal,unityFontStyleAndWeight=FontStyle.Bold,marginTop=3}});
            waiting.Clear();
            if(Has) for(int i=0;i<grid.tiles.Length;i++) if(pictures.TryGetValue(i,out var p) && p) map.Q("tile"+i).style.backgroundImage=p; else waiting.Enqueue(i);
            var here=map;
            map.schedule.Execute(()=>Draw(here)).Every(15).Until(()=>waiting.Count==0 || here!=map);
            Marks();
        }

        void Draw(VisualElement here)
        {
            if(here!=map || !Has) { waiting.Clear(); return; }
            double until=EditorApplication.timeSinceStartup+.03;
            int side=Mathf.Clamp(1024/Mathf.Max(grid.columns,grid.rows),32,256);
            try
            {
                while(waiting.Count>0 && EditorApplication.timeSinceStartup<until)
                {
                    int i=waiting.Dequeue();
                    map.Q("tile"+i).style.backgroundImage=pictures[i]=GroundPainter.Preview(grid,set,i,side,view);
                }
            }
            catch(InvalidDataException e) { waiting.Clear(); status.text=e.Message; }
        }

        void Legend()
        {
            var land=LandMap.Of(grid);
            IEnumerable<(string,Color)> items=view==GroundPainter.View.Classes && land?land.classes.Where(c=>c.percent>=.1f).Select(c=>($"{c.name} {c.percent:0.#}%",(Color)c.color)):
                view==GroundPainter.View.Result?set.rules.Where(r=>r.on).Select(r=>(r.name,r.colour)):Enumerable.Empty<(string,Color)>();
            foreach(var (name,colour) in items)
            {
                var item=new VisualElement{style={flexDirection=FlexDirection.Row,alignItems=Align.Center,marginRight=10}};
                item.Add(new VisualElement{style={width=10,height=10,marginRight=4,backgroundColor=colour}}); item.Add(new Label(name)); legend.Add(item);
            }
        }

        void Pick(int i,bool rectangle,bool more)
        {
            if(rectangle && last>=0)
            {
                int c=Columns, x0=Mathf.Min(last%c,i%c), x1=Mathf.Max(last%c,i%c), y0=Mathf.Min(last/c,i/c), y1=Mathf.Max(last/c,i/c);
                if(!more) chosen.Clear();
                for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++) if(!chosen.Contains(y*c+x)) chosen.Add(y*c+x);
            }
            else
            {
                bool alone=chosen.Count==1 && chosen[0]==i;
                if(!more) { chosen.Clear(); if(!alone) chosen.Add(i); }
                else if(!chosen.Remove(i)) chosen.Add(i);
                last=i;
            }
            Marks();
        }

        void Marks()
        {
            if(map==null || Columns==0) return;
            for(int i=0;i<Columns*Rows;i++)
            {
                var tile=map.Q("tile"+i);
                bool on=chosen.Contains(i); float width=on?2:.5f; var colour=on?Blue:Line;
                tile.style.borderTopWidth=tile.style.borderBottomWidth=tile.style.borderLeftWidth=tile.style.borderRightWidth=width;
                tile.style.borderTopColor=tile.style.borderBottomColor=tile.style.borderLeftColor=tile.style.borderRightColor=colour;
                tile.style.opacity=on || chosen.Count==0?1:.6f;
            }
            chosenText.text=chosen.Count==0?$"{Columns*Rows} tiles":$"{chosen.Count} of {Columns*Rows} tiles";
            var paint=rootVisualElement.Q<Button>("paint selected"); if(paint!=null) paint.SetEnabled(chosen.Count>0);
            if(Split) Reach();
        }

        /// <summary>Says what Edit Selected Tiles would open.</summary>
        void Reach()
        {
            var part=rootVisualElement.Q<Button>("edit selected");
            if(part==null) return;
            string why=StreamedWorld.OnlyWhole(world), text=why??"";
            bool can=why==null && chosen.Count>0 && StreamedWorld.CanEdit(world);
            if(why==null && chosen.Count==0) text=grid?"":"To work on some tiles only, select them on the map.";
            if(can)
            {
                var area=StreamedWorld.Reach(world,chosen); int extra=area.tiles.Length-chosen.Count;
                text=(area.tiles.Length==1?"Opens 1 tile":$"Opens {area.tiles.Length} tiles")+(area.parts.Length==0?".":$" and {(area.parts.Length==1?"1 part":area.parts.Length+" parts")} of the roads"+(extra==0?".":$": {extra} more than you selected, because the same roads shape them."));
                if(!StreamedWorld.ByTile(world.folder)) text+=" The first time, the editable world is taken apart into one scene for each tile, which opens all of it once. The scene it is in now stays as a copy.";
                if(grid && area.tiles.SequenceEqual(StreamedWorld.Editing(world))) { can=false; text=""; }
            }
            part.SetEnabled(can); reach.text=text; reach.style.display=text==""?DisplayStyle.None:DisplayStyle.Flex;
            told?.Invoke();
        }
    }
}
