using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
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
        [SerializeField] List<int> chosen=new List<int>();
        [SerializeField] GroundPainter.View view=GroundPainter.View.Picture;
        [SerializeField] bool describe;
        [SerializeField] List<string> open=new List<string>{"Import","Textures"};
        [SerializeField] HeightmapImporter.Options heightmap=new HeightmapImporter.Options();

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
        ScrollView cards;
        Label status, chosenText;
        readonly List<(VisualElement field,string words)> searched=new List<(VisualElement,string)>();
        readonly Dictionary<int,Texture2D> pictures=new Dictionary<int,Texture2D>();
        readonly Queue<int> waiting=new Queue<int>();
        int last=-1;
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
        public void Use(TerrainGrid other) { if(grid!=other) { grid=other; chosen.Clear(); } Rebuild(); }
        /// <summary>Selects tiles, in the order of TerrainGrid.tiles.</summary>
        public void Choose(IEnumerable<int> tiles) { chosen=tiles.Distinct().ToList(); Marks(); }
        public void Show(GroundPainter.View other) { view=other; Rebuild(); }
        /// <summary>Opens these cards and closes the others.</summary>
        public void OpenCards(params string[] names) { open=names.ToList(); Rebuild(); }

        void OnEnable() => Undo.undoRedoPerformed+=Redraw;
        void OnDisable() { Undo.undoRedoPerformed-=Redraw; Forget(); }
        void Forget() { waiting.Clear(); foreach(var p in pictures.Values) if(p) DestroyImmediate(p); pictures.Clear(); }
        void Redraw() { Forget(); Rebuild(); }

        bool Has => grid && grid.tiles!=null && grid.tiles.Length>0 && grid.tiles.All(t=>t && t.terrainData);

        public void CreateGUI() => Rebuild();

        void Rebuild()
        {
            var root=rootVisualElement;
            if(root==null) return;
            float scroll=cards!=null?cards.scrollOffset.y:0;
            root.Unbind(); root.Clear(); searched.Clear();
            me=new SerializedObject(this);
            set=Has?GroundSet.Of(grid):null;
            rules=set?new SerializedObject(set):null;
            chosen.RemoveAll(i=>!Has || i>=grid.tiles.Length);

            root.style.flexDirection=FlexDirection.Row;
            var left=new VisualElement{style={width=Length.Percent(50),minWidth=380,flexShrink=0,borderRightWidth=1,borderRightColor=Line}};
            var right=new VisualElement{style={flexGrow=1,flexShrink=1,paddingLeft=8,paddingRight=8,paddingTop=8,paddingBottom=6}};
            root.Add(left); root.Add(right);

            About(left);
            cards=new ScrollView{style={flexGrow=1}};
            left.Add(cards);
            Import(Card("Import","Brings a terrain into the scene: the package that YmirLand exports for Unity, or a heightmap from any program. Both give the same kind of grid."));
            if(Has)
            {
                Heights(Card("Heights","Changes the ground of the tiles selected on the map as one surface, so no seam appears between them. The change fades towards the tiles that are not selected. Undo works."));
                Seams(Card("Seams","Looks for neighbours whose borders do not meet, which show as cracks, and joins them. Terrains from YmirLand arrive without seams. They appear when tiles are edited one by one."));
                Textures(Card("Textures","Paints the ground with real textures by rules. Each rule says which land classes or colours, heights and slopes ask for a texture. See the result on the map before you paint."));
                Stream(Card("Streaming","Splits the grid into one scene for each tile. Near tiles load while the game runs, with the roads and buildings on them, and far ones show as a light mesh. For terrains too large to keep in memory."));
                Report(Card("Report","Checks what usually goes wrong: size, heights, seams, textures, and roads that float or are buried."));
            }
            Map(right);
            root.Bind(me);
            // These belong to the texture set. Bind(me) looks for them in the window, finds nothing and leaves them empty.
            if(rules!=null) { options.Bind(rules); ruleList.Bind(rules); }
            cards.schedule.Execute(()=>cards.scrollOffset=new Vector2(0,scroll)).ExecuteLater(30);
            Words();
        }

        // ---- the frame of the window

        void About(VisualElement parent)
        {
            var box=Box(parent); box.style.marginTop=8;
            box.Add(new Label("YmirLand Terrain Builder"){style={unityFontStyleAndWeight=FontStyle.Bold,fontSize=13}});
            box.Add(Note("Import a terrain, then shape it, texture it, and split it for large worlds. Click tiles on the map to work on some of them only."));
            var grids=new ObjectField("Terrain"){objectType=typeof(TerrainGrid),allowSceneObjects=true,value=grid,tooltip="The grid of terrain tiles to work on. The object that an import adds to the scene."};
            grids.RegisterValueChangedCallback(e=>Use(e.newValue as TerrainGrid));
            box.Add(grids);
            var row=Row(box);
            var find=new ToolbarSearchField{style={flexGrow=1,flexShrink=1,width=80},tooltip="Shows only the fields with these words."};
            find.RegisterValueChangedCallback(e=>Find(e.newValue));
            row.Add(find);
            row.Add(Press("Expand All","Opens every section.",()=> { open=new List<string>{"Import","Heights","Seams","Textures","Streaming","Report"}; Rebuild(); }));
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

        void Import(VisualElement body)
        {
            var row=Row(body); row.style.marginTop=0;
            row.Add(Press("YmirLand Terrain...","The terrain.json in the unity folder of an export.",()=>
            {
                string path=EditorUtility.OpenFilePanel("Select unity/terrain.json","","json");
                if(path!="") Do("Terrain imported.",()=>Made(TerrainImporter.Import(path)));
            }));
            row.Add(Press("Roads and Buildings...","The city.json of the same export. Roads level the ground below them, so change the heights before.",()=>
            {
                string path=EditorUtility.OpenFilePanel("Select city.json","","json");
                if(path=="") return;
                int what=EditorUtility.DisplayDialogComplex("YmirLand","What should be imported?","Roads","Cancel","Buildings");
                if(what==0 && !CityImporter.RoadsFit(path,grid)) return;
                if(what!=1) Do(what==0?"Roads imported.":"Buildings imported.",()=>Undo.RegisterCreatedObjectUndo(CityImporter.Import(path,grid,what==0),"Import YmirLand map"));
            },Has));
            var title=new Label("Heightmap from another program"){style={unityFontStyleAndWeight=FontStyle.Bold,marginTop=8}};
            body.Add(title);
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

        ICollection<int> Chosen => chosen.Count>0?chosen:Enumerable.Range(0,grid.tiles.Length).ToList();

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
                apply.tooltip=tool==HeightTool.Replace?"Lays a heightmap over the rectangle of the selected tiles. The range of its heights comes from the Import section.":"Changes the selected tiles.";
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

        void Stream(VisualElement body)
        {
            if(CityImporter.ArcadeShapes(grid)) body.Add(new HelpBox("The road network of Arcade Road Builder shapes this terrain as a whole and cannot be split into tiles yet.",HelpBoxMessageType.Warning));
            Field(body,"loadDistance"); Field(body,"farDetail"); Field(body,"keepSplines");
            Row(body).Add(Press("Split into Scenes","Makes a scene for each tile and a TerrainStreamer in this scene. The whole grid moves to Source.unity, where you can edit it and split it again.",()=>
            {
                if(!EditorUtility.DisplayDialog("YmirLand",$"Split {grid.tiles.Length} tiles into scenes that load by distance? The grid moves to its own scene, where you can still edit it.","Split","Cancel")) return;
                Do("Split. Press Play to see the tiles load around the camera.",()=>
                {
                    var made=Streaming.Build(grid,new Streaming.Options{loadDistance=loadDistance,farDetail=farDetail,keepSplines=keepSplines});
                    grid=null; if(made) Selection.activeGameObject=made.gameObject;
                });
            },!CityImporter.ArcadeShapes(grid)));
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
            if(!Has)
            {
                parent.Add(new Label("Import a terrain, or choose one that is in the scene."){style={flexGrow=1,unityTextAlign=TextAnchor.MiddleCenter,whiteSpace=WhiteSpace.Normal,opacity=.7f}});
                parent.Add(status=new Label());
                return;
            }
            var bar=Row(parent); bar.style.marginTop=0;
            var views=new EnumField(view){style={width=110},tooltip="What the map shows. Picture: the map from above. Classes: the land classes. Result: what the texture rules would paint. Height and Slope: the ground itself."};
            views.RegisterValueChangedCallback(e=> { view=(GroundPainter.View)e.newValue; Redraw(); });
            bar.Add(views);
            bar.Add(Press("All","Selects every tile.",()=>Choose(Enumerable.Range(0,grid.tiles.Length))));
            bar.Add(Press("None","Clears the selection.",()=>Choose(new int[0])));
            bar.Add(Press("Find in Scene","Moves the scene view to the selected tiles.",()=>
            {
                Selection.objects=Chosen.Select(i=>(UnityEngine.Object)grid.tiles[i].gameObject).ToArray();
                if(SceneView.lastActiveSceneView) SceneView.lastActiveSceneView.FrameSelected();
            }));
            bar.Add(chosenText=new Label{style={marginLeft=6,opacity=.8f}});
            var frame=new VisualElement{style={flexGrow=1,flexShrink=1,marginTop=6,alignItems=Align.Center,justifyContent=Justify.Center}};
            map=new VisualElement{style={flexShrink=0}};
            frame.Add(map); parent.Add(frame);
            for(int row=0;row<grid.rows;row++)
            {
                var line=new VisualElement{style={flexDirection=FlexDirection.Row,flexGrow=1,flexBasis=0}};
                map.Add(line);
                for(int x=0;x<grid.columns;x++)
                {
                    int i=row*grid.columns+x;
                    var b=grid.tiles[i].terrainData.bounds; float low=grid.tiles[i].transform.position.y;
                    var tile=new VisualElement{name="tile"+i,tooltip=$"Column {x}, row {row}. {low+b.min.y:0} to {low+b.max.y:0} m",style={flexGrow=1,flexBasis=0,backgroundColor=new Color(.15f,.16f,.18f)}};
                    tile.RegisterCallback<PointerDownEvent>(e=>Pick(i,e.shiftKey,e.actionKey));
                    line.Add(tile);
                }
            }
            frame.RegisterCallback<GeometryChangedEvent>(e=>
            {
                float side=Mathf.Min(e.newRect.width/grid.columns,e.newRect.height/grid.rows);
                map.style.width=side*grid.columns; map.style.height=side*grid.rows;
            });
            legend=Row(parent); Legend();
            parent.Add(new Label("Click selects a tile, Ctrl or Cmd adds or removes one, Shift takes the rectangle up to it. North is up."){style={opacity=.6f,whiteSpace=WhiteSpace.Normal,fontSize=11,marginTop=3}});
            parent.Add(status=new Label{style={whiteSpace=WhiteSpace.Normal,unityFontStyleAndWeight=FontStyle.Bold,marginTop=3}});
            waiting.Clear();
            for(int i=0;i<grid.tiles.Length;i++) if(pictures.TryGetValue(i,out var p) && p) map.Q("tile"+i).style.backgroundImage=p; else waiting.Enqueue(i);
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
                int c=grid.columns, x0=Mathf.Min(last%c,i%c), x1=Mathf.Max(last%c,i%c), y0=Mathf.Min(last/c,i/c), y1=Mathf.Max(last/c,i/c);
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
            if(map==null || !Has) return;
            for(int i=0;i<grid.tiles.Length;i++)
            {
                var tile=map.Q("tile"+i);
                bool on=chosen.Contains(i); float width=on?2:.5f; var colour=on?Blue:Line;
                tile.style.borderTopWidth=tile.style.borderBottomWidth=tile.style.borderLeftWidth=tile.style.borderRightWidth=width;
                tile.style.borderTopColor=tile.style.borderBottomColor=tile.style.borderLeftColor=tile.style.borderRightColor=colour;
                tile.style.opacity=on || chosen.Count==0?1:.6f;
            }
            chosenText.text=chosen.Count==0?$"{grid.tiles.Length} tiles":$"{chosen.Count} of {grid.tiles.Length} tiles";
            var paint=rootVisualElement.Q<Button>("paint selected"); if(paint!=null) paint.SetEnabled(chosen.Count>0);
        }
    }
}
