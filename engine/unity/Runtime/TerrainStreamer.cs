using System;
using System.Collections.Generic;
using System.Diagnostics;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace YmirLand
{
    /// <summary>Keeps the tiles of a large terrain near the camera and the players in memory, and only a light picture of
    /// the others. Each tile is a scene. The camera and every PhysicsFocus count. Built by Tools ▸ YmirLand ▸ Split
    /// World into Tiles.</summary>
    [DisallowMultipleComponent]
    public sealed class TerrainStreamer : MonoBehaviour
    {
        [Serializable]
        public struct Tile
        {
            public string scene;      // path of its scene
            public Bounds bounds;     // with what stands on it, in local space
            public Vector3 corner;    // where its root goes, in local space
            public Renderer far;      // what is seen while it is not loaded
        }

        [Serializable]
        public struct Group
        {
            [Tooltip("Folder of the world that these things are in.")] public string name;
            [Tooltip("Metres around the camera and the players where they are shown. 0 shows them as far as tiles are loaded."), Min(0)] public float distance;
        }

        [Tooltip("Metres around the camera and the players where tiles are loaded. More looks better far away and takes more memory."), Min(1)]
        public float loadDistance=3000;
        [Tooltip("Extra metres before a tile behind you leaves. It keeps a tile from coming and going when you turn around at its border."), Min(0)]
        public float margin=500;
        [Tooltip("Metres where the ground is solid. Far tiles need no collider, and making one takes time."), Min(1)]
        public float solidDistance=600;
        [Tooltip("Tiles that load at the same time. One is smoother, more is faster."), Range(1,8)]
        public int atOnce=1;
        [Tooltip("Milliseconds a frame may spend on showing the roads, buildings and trees of a new tile."), Min(.1f)]
        public float budget=1.5f;
        [Tooltip("Follow the main camera, besides the objects with a PhysicsFocus. A server without a camera turns it off.")]
        public bool useMainCamera=true;
        [Tooltip("Metres from the origin at which the world moves back to it. Positions tens of kilometres away tremble. 0 never moves it."), Min(0)]
        public float recentreDistance;
        [Tooltip("Move every object of the loaded scenes with the world. Off: listen to WorldMoved and move your own.")]
        public bool moveEverything=true;

        [Tooltip("How far each group of things is shown: houses farther than trees, and trees farther than stones. A folder without a distance takes that of the folder it is in.")]
        public Group[] groups=Array.Empty<Group>();

        [HideInInspector] public int columns, rows;
        [HideInInspector] public float tileSize;
        [HideInInspector] public string folder;   // of its scenes, with the editable world beside them
        [HideInInspector] public Tile[] tiles=Array.Empty<Tile>();

        enum State : byte { Out, Loading, In, Leaving }

        /// <summary>How a tile is loaded. Replace both to keep tiles in Addressables, for example.</summary>
        public static Func<string,AsyncOperation> LoadScene=DefaultLoad;
        public static Func<Scene,AsyncOperation> UnloadScene=s=>SceneManager.UnloadSceneAsync(s);

        /// <summary>The world moved by this much, to bring the player back to the origin. Add it to positions you keep.</summary>
        public static event Action<Vector3> WorldMoved;
        /// <summary>A tile is ready (true) or about to leave (false).</summary>
        public event Action<StreamedTile,bool> TileChanged;

        State[] states=Array.Empty<State>();
        StreamedTile[] roots=Array.Empty<StreamedTile>();
        readonly List<Vector3> points=new List<Vector3>();
        bool[][][] shown=Array.Empty<bool[][]>();   // cells that are on, for each group of each tile
        int looked;
        readonly Queue<(GameObject item,bool on)> hidden=new Queue<(GameObject,bool)>();
        readonly Stopwatch clock=new Stopwatch();
        readonly Dictionary<UnityEngine.Object,int> users=new Dictionary<UnityEngine.Object,int>();   // loaded tiles for each asset
        readonly List<UnityEngine.Object> gone=new List<UnityEngine.Object>();
        int loading;
        double movedX, movedZ;
        static readonly int Moved=Shader.PropertyToID("_YmirMoved");

        public int LoadedCount { get; private set; }
        /// <summary>Whether everything within reach is loaded and shown.</summary>
        public bool Settled { get; private set; }
        /// <summary>The terrain of a tile, or null while it is not loaded. Row 0 is the north.</summary>
        public Terrain At(int column,int row) => column<0 || row<0 || column>=columns || row>=rows || roots.Length==0 || !roots[row*columns+column] ? null : roots[row*columns+column].terrain;
        /// <summary>Where a point would be if the world had never moved, in metres east and north.</summary>
        public (double x,double z) Fixed(Vector3 position) => (position.x-movedX,position.z-movedZ);

        static AsyncOperation DefaultLoad(string path)
        {
#if UNITY_EDITOR   // plays without the scenes in the build settings
            return UnityEditor.SceneManagement.EditorSceneManager.LoadSceneAsyncInPlayMode(path,new LoadSceneParameters(LoadSceneMode.Additive));
#else
            return SceneManager.LoadSceneAsync(path,LoadSceneMode.Additive);
#endif
        }

        void OnEnable()
        {
            states=new State[tiles.Length]; roots=new StreamedTile[tiles.Length]; shown=new bool[tiles.Length][][]; loading=0; LoadedCount=0; hidden.Clear();
            foreach(var tile in tiles) if(tile.far) tile.far.enabled=true;
        }

        void OnDisable()
        {
            Shader.SetGlobalVector(Moved,Vector4.zero);
            for(int i=0;i<tiles.Length;i++) if(states[i]==State.In && roots[i] && roots[i].gameObject.scene.isLoaded) Leave(i);
        }

        void Update()
        {
            if(states.Length!=tiles.Length) return;
            if(gone.Count>0 && loading==0) Free();   // a tile that is on its way may need them
            Look();
            if(points.Count>0)
            {
                Recentre();
                Choose();
                // One tile a frame is soon enough: nobody runs past a cell in the time a round takes.
                for(int k=0;k<tiles.Length;k++) { looked=(looked+1)%tiles.Length; if(states[looked]==State.In) { Reveal(looked); break; } }
            }
            Show();
        }

        void Look()
        {
            points.Clear();
            CityColliders.Positions(gameObject.scene,points);
            var camera=useMainCamera?Camera.main:null;
            if(camera) points.Add(camera.transform.position);
        }

        void Choose()
        {
            int next=-1; float nearest=loadDistance;
            for(int i=0;i<tiles.Length;i++)
            {
                float away=Away(tiles[i].bounds);
                if(states[i]==State.In)
                {
                    if(away>loadDistance+margin) { Leave(i); continue; }
                    var ground=roots[i].ground;
                    if(ground && ground.enabled!=(away<=solidDistance) && (ground.enabled?away>solidDistance+margin:true)) ground.enabled=!ground.enabled;
                }
                else if(states[i]==State.Out && away<=nearest) { next=i; nearest=away; }
            }
            if(next>=0 && loading<atOnce) Enter(next);
            Settled=next<0 && loading==0 && hidden.Count==0;
        }

        /// <summary>Metres to the nearest point, seen from above.</summary>
        float Away(Bounds box)
        {
            Vector3 low=box.min+transform.position, high=box.max+transform.position;
            float best=float.MaxValue;
            foreach(var p in points)
            {
                float x=Mathf.Max(low.x-p.x,0,p.x-high.x), z=Mathf.Max(low.z-p.z,0,p.z-high.z);
                best=Mathf.Min(best,x*x+z*z);
            }
            return Mathf.Sqrt(best);
        }

        void Enter(int i)
        {
            states[i]=State.Loading; loading++;
            string path=tiles[i].scene;
            var work=LoadScene(path);
            if(work==null) { loading--; states[i]=State.Leaving; UnityEngine.Debug.LogError("YmirLand: the scene of a tile is missing from the build: "+path,this); return; }
            work.completed+=_=>Entered(i,SceneManager.GetSceneByPath(path));
        }

        void Entered(int i,Scene scene)
        {
            loading--;
            StreamedTile root=null;
            if(scene.IsValid()) foreach(var item in scene.GetRootGameObjects()) if(item.TryGetComponent(out root)) break;
            if(!root) { states[i]=State.Leaving; return; }
            if(!this || !isActiveAndEnabled) { UnloadScene(scene); return; }
            root.transform.position=transform.position+tiles[i].corner;   // the world may have moved
            roots[i]=root; states[i]=State.In; LoadedCount++;
            foreach(var item in root.own) if(item) users[item]=users.TryGetValue(item,out int n)?n+1:1;
            Join(i);
            if(tiles[i].far) tiles[i].far.enabled=false;
            if(root.groups.Length>0)
            {
                shown[i]=new bool[root.groups.Length][];
                for(int g=0;g<root.groups.Length;g++) shown[i][g]=new bool[root.groups[g].cells.Length];
                Reveal(i);
            }
            else foreach(var item in root.content) if(item) hidden.Enqueue((item,true));   // made by an older version
            TileChanged?.Invoke(root,true);
        }

        void Leave(int i)
        {
            var root=roots[i];
            TileChanged?.Invoke(root,false);
            if(tiles[i].far) tiles[i].far.enabled=true;
            roots[i]=null; shown[i]=null; states[i]=State.Leaving; LoadedCount--;
            var own=root.own;
            foreach(var item in own) if(item && users.TryGetValue(item,out int n)) { if(n>1) users[item]=n-1; else users.Remove(item); }
            var work=UnloadScene(root.gameObject.scene);
            if(work==null) { states[i]=State.Out; return; }
            work.completed+=_=>
            {
                gone.AddRange(own);
                if(this && i<states.Length) states[i]=State.Out;
                if(!this || !isActiveAndEnabled) Free();
            };
        }

        /// <summary>Unity keeps the assets of a scene that left. Taking out just these avoids a search of the whole memory.
        /// The ground beside a road may show the picture of the next tile, so what a loaded tile uses stays.</summary>
        void Free()
        {
            foreach(var item in gone) if(item && !users.ContainsKey(item)) Resources.UnloadAsset(item);
            gone.Clear();
        }

        /// <summary>Neighbours keep the same detail on both sides of a border.</summary>
        void Join(int i)
        {
            int x=i%columns, row=i/columns;
            for(int k=0;k<5;k++)
            {
                int cx=x+(k==1?-1:k==2?1:0), cr=row+(k==3?-1:k==4?1:0);
                var tile=At(cx,cr);
                if(tile) tile.SetNeighbors(At(cx-1,cr),At(cx,cr-1),At(cx+1,cr),At(cx,cr+1));
            }
        }

        /// <summary>Metres around the camera and the players where a group is shown. A tile that is not loaded shows nothing.</summary>
        public float DistanceOf(string group)
        {
            for(string name=group;;)
            {
                foreach(var g in groups) if(g.distance>0 && g.name==name) return Mathf.Min(g.distance,loadDistance);
                if(!above.TryGetValue(name,out string up)) { int at=name.LastIndexOf('/'); above[name]=up=at<0?null:name.Substring(0,at); }
                if(up==null) return float.PositiveInfinity;
                name=up;
            }
        }
        // The group that each one is in. Asked many times a frame, so the names are not made again.
        static readonly Dictionary<string,string> above=new Dictionary<string,string>();

        /// <summary>Changes how far a group is shown, also while the game runs. 0 shows it as far as tiles are loaded.</summary>
        public void SetDistance(string group,float distance)
        {
            for(int g=0;g<groups.Length;g++) if(groups[g].name==group) { groups[g].distance=Mathf.Max(0,distance); return; }
            Array.Resize(ref groups,groups.Length+1); groups[groups.Length-1]=new Group { name=group, distance=Mathf.Max(0,distance) };
        }

        /// <summary>Switches the cells of a tile on and off by the distance of their group.</summary>
        void Reveal(int i)
        {
            var root=roots[i]; var on=shown[i];
            if(on==null || !root) return;
            Vector3 at=root.transform.position;
            for(int g=0;g<on.Length;g++)
            {
                float reach=DistanceOf(root.groups[g].name); var cells=root.groups[g].cells;
                float stay=reach+Mathf.Max(20,reach*.1f);   // so that it does not come and go at the border
                for(int c=0;c<cells.Length;c++)
                {
                    bool now=true;
                    if(!float.IsPositiveInfinity(reach))
                    {
                        float limit=on[g][c]?stay:reach; now=false; var area=cells[c].area;
                        foreach(var p in points)
                        {
                            float x=Mathf.Max(at.x+area.xMin-p.x,0,p.x-at.x-area.xMax), z=Mathf.Max(at.z+area.yMin-p.z,0,p.z-at.z-area.yMax);
                            if(x*x+z*z<=limit*limit) { now=true; break; }
                        }
                    }
                    if(now==on[g][c]) continue;
                    on[g][c]=now;
                    foreach(var item in cells[c].items) if(item) hidden.Enqueue((item,now));
                }
            }
        }

        void Show()
        {
            if(hidden.Count==0) return;
            clock.Restart();
            while(hidden.Count>0 && clock.Elapsed.TotalMilliseconds<budget)
            {
                var (item,on)=hidden.Dequeue();
                if(item) item.SetActive(on);
            }
        }

        void Recentre()
        {
            if(recentreDistance<=0) return;
            var p=points[points.Count-1];   // the camera, when there is one
            if(p.x*p.x+p.z*p.z<recentreDistance*recentreDistance) return;
            Move(new Vector3(-Mathf.Round(p.x),0,-Mathf.Round(p.z)));
        }

        /// <summary>Moves the whole world, and tells WorldMoved.</summary>
        public void Move(Vector3 by)
        {
            movedX+=by.x; movedZ+=by.z;
            Shader.SetGlobalVector(Moved,new Vector4((float)movedX,0,(float)movedZ,0));
            if(moveEverything)
                for(int s=0;s<SceneManager.sceneCount;s++)
                {
                    var scene=SceneManager.GetSceneAt(s);
                    if(scene.isLoaded) foreach(var item in scene.GetRootGameObjects()) item.transform.position+=by;
                }
            else
            {
                transform.root.position+=by;
                foreach(var root in roots) if(root) root.transform.position+=by;
            }
            Physics.SyncTransforms();
            for(int k=0;k<points.Count;k++) points[k]+=by;
            WorldMoved?.Invoke(by);
        }

        void OnDrawGizmosSelected()
        {
            for(int i=0;i<tiles.Length;i++)
            {
                var state=i<states.Length?states[i]:State.Out;
                Gizmos.color=state==State.In?Color.green:state==State.Loading?Color.yellow:new Color(1,1,1,.25f);
                Gizmos.DrawWireCube(transform.position+tiles[i].bounds.center,tiles[i].bounds.size);
            }
            var camera=Camera.main;
            if(!camera) return;
            Gizmos.color=Color.cyan;
            Gizmos.DrawWireSphere(camera.transform.position,loadDistance);
        }
    }
}
