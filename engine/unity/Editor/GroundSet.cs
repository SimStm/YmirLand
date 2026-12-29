using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>Which texture goes where: the rules that paint a grid. One asset can dress many terrains.</summary>
    [CreateAssetMenu(menuName="YmirLand/Ground Texture Set",fileName="Ground Textures")]
    public sealed class GroundSet : ScriptableObject
    {
        public enum Source { LandClasses, Colours }

        [Serializable]
        public sealed class Rule
        {
            public string name="Texture";
            [Tooltip("The texture, normal and mask maps to paint. Any Terrain Layer works.")]
            public TerrainLayer layer;
            [Tooltip("A texture that comes with the package, used while Layer is empty.")]
            public string builtIn="";
            [Tooltip("Paint this one. Off keeps the rule for later.")]
            public bool on=true;
            [Tooltip("Turns and mirrors pieces of the texture so that its repeat does not show. Costs up to two more reads of the texture where pieces meet. Off for textures with a direction, such as planks.")]
            public bool breakRepeat=true;
            [Tooltip("Depth of the stones and tufts in meters, seen when Show Relief is on. 0 is flat.")]
            [Range(0,.3f)] public float relief=.03f;
            [Tooltip("Land classes that ask for this texture.")]
            public int classes;
            [Tooltip("Colour in the picture that asks for this texture.")]
            public Color colour=Color.grey;
            [Tooltip("How far from that colour still counts. Low picks only that colour.")]
            [Range(.02f,1)] public float tolerance=.2f;
            [Tooltip("Lies over the others wherever its height and slope fit, whatever the class or colour. For rock on steep ground.")]
            public bool onTop;
            [Tooltip("Heights in meters above the sea where it may appear.")]
            public float lowest=-20000, highest=20000;
            [Tooltip("Slopes in degrees where it may appear.")]
            [Range(0,90)] public float gentlest=0, steepest=90;
            [Tooltip("Wins against its neighbours more often above 1, less often below.")]
            [Range(.05f,4)] public float strength=1;

            public bool Has(int id) => (classes>>id&1)!=0;
        }

        public Source source=Source.LandClasses;
        [Tooltip("Picture to read the colours from, laid over the whole grid. Empty uses the picture of each tile.")]
        public Texture2D picture;
        [Tooltip("Meters between the painted points. 1 is sharp enough for driving. Each halving takes four times the memory. A tile has 1024 points a side at most.")]
        [Range(.5f,16)] public float spacing=1;
        [Tooltip("Meters over which one texture gives way to the next.")]
        [Range(0,40)] public float border=8;
        [Tooltip("How ragged the borders are, in meters. The land classes come in squares of 10 m: this hides them.")]
        [Range(0,30)] public float ragged=7;
        [Tooltip("How much of the picture of the map covers the textures far away. A forest then has the colour of its trees, not of its soil. 0 shows only the textures.")]
        [Range(0,1)] public float pictureFar=.9f;
        [Tooltip("How much of it stays close to the camera, so that the ground near you has the tone of the rest. High values hide the textures.")]
        [Range(0,1)] public float pictureNear=.25f;
        [Tooltip("Meters from the camera where the picture starts to grow.")]
        [Min(0)] public float pictureFrom=60;
        [Tooltip("Meters from the camera where it reaches its full amount.")]
        [Min(1)] public float pictureTo=900;
        [Tooltip("Shows the stones and tufts with real depth near the camera, where a rule has relief. The most expensive option of the terrain shader.")]
        public bool showRelief;
        public List<Rule> rules=new List<Rule>();

        static int Mask(params string[] names)
        {
            int all=0;
            foreach(string name in names) all|=1<<1+Array.IndexOf(new[]{"water","sand","soil","rock","snow","grass","shrub","tree","crop","built","wetland"},name);
            return all;
        }

        static Rule New(string name,string file,float relief,Color colour,params string[] classes) => new Rule{name=name,builtIn=file,relief=relief,colour=colour,classes=Mask(classes)};

        /// <summary>Rules for the classes that YmirLand exports, with the textures of the package.</summary>
        public static GroundSet Natural()
        {
            var set=CreateInstance<GroundSet>();
            set.name="Ground Textures";
            set.rules=new List<Rule>{
                New("Grass","grass",.02f,new Color(.28f,.33f,.21f),"grass"),
                New("Dry grass","grass_dry",.02f,new Color(.6f,.54f,.4f),"shrub","crop"),
                New("Forest floor","forest",.03f,new Color(.13f,.2f,.1f),"tree"),
                New("Soil","soil",.03f,new Color(.42f,.33f,.25f),"soil","wetland"),
                New("Sand","sand",.02f,new Color(.84f,.76f,.64f),"sand","water"),
                New("Snow","snow",.03f,new Color(.92f,.94f,.96f),"snow"),
                New("Town","concrete",.01f,new Color(.55f,.55f,.55f),"built"),
                New("Rock","rock",.12f,new Color(.48f,.49f,.5f),"rock")
            };
            var rock=set.rules[7];
            rock.onTop=true; rock.gentlest=38; rock.breakRepeat=true;
            return set;
        }

        /// <summary>The set of a grid: the asset beside its terrain, made on first use.</summary>
        public static GroundSet Of(TerrainGrid grid)
        {
            string path=Ground.Folder(grid.tiles[0])+"/Ground Textures.asset";
            var set=AssetDatabase.LoadAssetAtPath<GroundSet>(path);
            if(set) return set;
            set=Natural();
            if(!LandMap.Of(grid)) set.source=Source.Colours;
            AssetDatabase.CreateAsset(set,path);
            return set;
        }
    }
}
