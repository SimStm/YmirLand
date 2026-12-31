using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.UIElements;
using UnityEngine;
using UnityEngine.UIElements;

namespace YmirLand.Editor
{
    /// <summary>What the map says about the leaves of a tree. Any: a model for the trees whose type has no model of its own, or is not in the map.</summary>
    public enum TreeKind { Any, Broadleaved, Needleleaved, Palm }

    /// <summary>One prefab to plant. A type may have as many as you want: each tree of the map takes one of them.</summary>
    [Serializable]
    public sealed class TreeModel
    {
        public GameObject prefab;
        public TreeKind kind;
        /// <summary>How often it is planted, compared with the other models of the same type. 0: never.</summary>
        public float share=1;
    }

    public static partial class CityImporter
    {
        /// <summary>The models for the trees of a map. The map decides where the trees are, how many and how tall; the type of each decides the models it can take.</summary>
        public sealed class TreePalette
        {
            /// <summary>As many as you want, of any type.</summary>
            public List<TreeModel> models=new List<TreeModel>();
            /// <summary>The short way for one model of each type. They join the list.</summary>
            public GameObject fallback, broadleaved, needleleaved, palm;

            static bool Good(TreeModel m) => m!=null && m.prefab && m.share>0;
            IEnumerable<TreeModel> Given => new[]{(fallback,TreeKind.Any),(broadleaved,TreeKind.Broadleaved),(needleleaved,TreeKind.Needleleaved),(palm,TreeKind.Palm)}
                .Select(p=>new TreeModel{prefab=p.Item1,kind=p.Item2}).Concat(models??new List<TreeModel>()).Where(Good);

            /// <summary>All the prefabs that can be planted.</summary>
            public GameObject[] Prefabs => Given.Select(m=>m.prefab).Distinct().ToArray();
            public bool Any => Given.Any();

            /// <summary>Whether trees of this type get a model. Any stands for the trees whose type the map does not tell.</summary>
            public bool Has(TreeKind kind) => Given.Any(m=>m.kind==kind || m.kind==TreeKind.Any);

            /// <summary>The models that trees of this type can take: those of the type, or else those of Any.</summary>
            internal TreeModel[] Of(TreeKind kind) { var all=Given.ToArray(); var own=Array.FindAll(all,m=>m.kind==kind); return own.Length>0?own:Array.FindAll(all,m=>m.kind==TreeKind.Any); }

            public GameObject Pick(string leaf) => Pick(leaf,"");
            /// <summary>The model of one tree, or null. The same tree always gets the same one.</summary>
            public GameObject Pick(string leaf,string id) => Pick(Of(KindOf(leaf)),id);

            internal static GameObject Pick(TreeModel[] from,string id)
            {
                float all=0; foreach(var m in from) all+=m.share;
                uint h=2166136261;
                foreach(char c in id??"") h=unchecked((h^c)*16777619);
                unchecked { h^=h>>16; h*=0x85ebca6b; h^=h>>13; h*=0xc2b2ae35; h^=h>>16; }   // ids that count up would fall in rows
                double at=h/4294967296.0*all;
                foreach(var m in from) if((at-=m.share)<0) return m.prefab;
                return from.Length>0?from[from.Length-1].prefab:null;
            }
        }

        internal static TreeKind KindOf(string leaf) => leaf=="broadleaved"?TreeKind.Broadleaved:leaf=="needleleaved"?TreeKind.Needleleaved:leaf=="palm"?TreeKind.Palm:TreeKind.Any;
    }

    /// <summary>The list of models in a window: one row for each, and more by dragging prefabs or folders onto it.</summary>
    public sealed class TreeList : VisualElement
    {
        static readonly string[] Needles={"pine","fir","spruce","cedar","cypress","larch","conifer","juniper","redwood","sequoia","araucaria","hemlock","yew","pinus","picea","abies","pinheiro","cipreste","needle"};
        static readonly string[] Palms={"palm","coconut","coqueiro","palmeira"};
        static readonly string[] Leaves={"oak","birch","maple","beech","willow","poplar","elm","ash","linden","platan","olive","eucalypt","acacia","chestnut","carvalho","ipe","broadlea"};

        readonly UnityEngine.Object owner; readonly List<TreeModel> models; readonly Action changed; readonly List<Label> shares=new List<Label>();

        /// <param name="owner">The window that keeps the list, for undo.</param>
        public TreeList(UnityEngine.Object owner,List<TreeModel> models,Action changed)
        {
            this.owner=owner; this.models=models; this.changed=changed; name="tree models";
            if(models.Count>0) Add(Line(Head("Prefab",0),Head("Type",112),Head("How Often",124)));
            foreach(var model in models) Add(Row(model));
            Tell();
            var drop=new Label("Drag tree prefabs here, as many as you want, or a folder with them."){name="drop",style={
                whiteSpace=WhiteSpace.Normal,unityTextAlign=TextAnchor.MiddleCenter,paddingTop=8,paddingBottom=8,marginTop=4,opacity=.8f,backgroundColor=new Color(.5f,.5f,.5f,.12f)}};
            Add(drop);
            Add(new Button(()=>Change(()=>models.Add(new TreeModel()),true)){text="Add Tree",tooltip="Adds an empty row.",style={alignSelf=Align.FlexStart,marginTop=4}});
            RegisterCallback<DragUpdatedEvent>(e=> { if(Prefabs(DragAndDrop.objectReferences).Any()) { DragAndDrop.visualMode=DragAndDropVisualMode.Copy; e.StopPropagation(); } });
            RegisterCallback<DragPerformEvent>(e=>
            {
                var brought=DragAndDrop.objectReferences;
                if(!Prefabs(brought).Any()) return;
                DragAndDrop.AcceptDrag(); e.StopPropagation(); Bring(brought);
            });
        }

        /// <summary>Adds prefabs, and those in folders. One that is in the list already is not added again. The type comes from the name, where it says one.</summary>
        public void Bring(params UnityEngine.Object[] brought) => Change(()=>
        {
            foreach(var prefab in Prefabs(brought))
                if(!models.Any(m=>m.prefab==prefab)) models.Add(new TreeModel{prefab=prefab,kind=Guess(prefab.name)});
            models.RemoveAll(m=>!m.prefab);
        },true);

        static IEnumerable<GameObject> Prefabs(UnityEngine.Object[] from) => from.SelectMany(o=>
            o is GameObject g?PrefabUtility.IsPartOfPrefabAsset(g)?new[]{g}:new GameObject[0]:
            o && AssetDatabase.IsValidFolder(AssetDatabase.GetAssetPath(o))?AssetDatabase.FindAssets("t:Prefab t:Model",new[]{AssetDatabase.GetAssetPath(o)})
                .Select(id=>AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath(id))).ToArray():new GameObject[0]).Where(g=>g).Distinct();

        internal static TreeKind Guess(string name)
        {
            var words=System.Text.RegularExpressions.Regex.Matches(name,"[A-Z]?[a-z]+|[A-Z]+").Cast<System.Text.RegularExpressions.Match>().Select(m=>m.Value.ToLowerInvariant()).ToArray();
            bool Is(string[] of) => words.Any(w=>of.Any(k=>w==k || w==k+"s" || k.Length>4 && w.StartsWith(k)));
            return Is(Palms)?TreeKind.Palm:Is(Needles)?TreeKind.Needleleaved:Is(Leaves)?TreeKind.Broadleaved:TreeKind.Any;
        }

        void Change(Action action,bool redraw)
        {
            Undo.RecordObject(owner,"Tree Models"); action();
            if(redraw) changed(); else Tell();
        }

        static VisualElement Line(params VisualElement[] parts) { var line=new VisualElement{style={flexDirection=FlexDirection.Row,alignItems=Align.Center}}; foreach(var p in parts) line.Add(p); return line; }
        static Label Head(string text,float width) { var l=new Label(text){style={opacity=.65f,fontSize=11,marginLeft=3}}; if(width>0) l.style.width=width; else l.style.flexGrow=1; return l; }

        VisualElement Row(TreeModel model)
        {
            var prefab=new ObjectField{objectType=typeof(GameObject),allowSceneObjects=false,value=model.prefab,tooltip="Prefab or model of a tree. Its height is changed to the one in the map.",style={flexGrow=1,flexShrink=1,flexBasis=0}};
            prefab.RegisterValueChangedCallback(e=>Change(()=>model.prefab=(GameObject)e.newValue,true));
            var kind=new EnumField(model.kind){tooltip="Which trees of the map take this model. Any: the trees whose type has no model of its own, or is not in the map.",style={width=108,flexShrink=0}};
            kind.RegisterValueChangedCallback(e=>Change(()=>model.kind=(TreeKind)e.newValue,true));
            var share=new Slider(.05f,1){value=model.share,tooltip="How often this model is planted, compared with the others of the same type.",style={width=64,flexShrink=0}};
            share.RegisterValueChangedCallback(e=>Change(()=>model.share=e.newValue,false));
            var says=new Label{style={width=36,flexShrink=0,unityTextAlign=TextAnchor.MiddleRight}}; shares.Add(says);
            return Line(prefab,kind,share,says,new Button(()=>Change(()=>models.Remove(model),true)){text="✕",tooltip="Removes this model from the list.",style={width=20,flexShrink=0}});
        }

        void Tell()
        {
            for(int i=0;i<shares.Count && i<models.Count;i++)
            {
                float all=models.Where(m=>m.prefab && m.kind==models[i].kind).Sum(m=>m.share);
                shares[i].text=models[i].prefab && all>0?$"{models[i].share/all*100:0}%":"";
            }
        }
    }
}
