using System.Collections.Generic;
using UnityEngine;

namespace YmirLand
{
    /// <summary>Building colliders of an imported city, switched on only around the players. Everything that must hit
    /// buildings needs a focus: a PhysicsFocus component, or CityColliders.AddFocus from a script. A server adds one for
    /// each player, a client one for its own. Without any focus the main camera is used.</summary>
    [DisallowMultipleComponent]
    public sealed class CityColliders : MonoBehaviour
    {
        const float Cell=64;

        [Tooltip("Keep every building solid, wherever the players are.")]
        [SerializeField] bool everywhere;
        [Tooltip("Metres around each focus where buildings are solid. A focus may ask for another distance."), Min(1)]
        public float radius=150;
        [Tooltip("Extra metres before a building behind you stops being solid again."), Min(1)]
        public float margin=40;
        [Tooltip("Follow the main camera while no focus is registered.")]
        public bool useMainCamera=true;

        [SerializeField,HideInInspector] MeshCollider[] colliders=new MeshCollider[0];
        [SerializeField,HideInInspector] Rect[] areas=new Rect[0];   // seen from above, in local space

        struct Focus { public Transform at; public float radius; }
        static readonly List<Focus> focuses=new List<Focus>();

        readonly Dictionary<Vector2Int,List<int>> cells=new Dictionary<Vector2Int,List<int>>();
        readonly List<int> active=new List<int>();
        readonly List<Vector3> now=new List<Vector3>(), before=new List<Vector3>();   // x, z, radius
        bool ready, wasEverywhere;

        /// <summary>Keep every building solid, wherever the players are.</summary>
        public bool Everywhere { get => everywhere; set { everywhere=value; if(isActiveAndEnabled) Refresh(); } }
        /// <summary>Building colliders of the city.</summary>
        public int Count => colliders.Length;
        /// <summary>How many of them are on now.</summary>
        public int ActiveCount => everywhere?colliders.Length:active.Count;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Forget() => focuses.Clear();   // not Reset, which Unity calls on every new component

        /// <summary>Buildings around this transform become solid, in every city of its physics scene. A radius of 0 uses the
        /// one of the city. Adding it again changes the radius.</summary>
        public static void AddFocus(Transform at,float radius=0)
        {
            if(!at) return;
            RemoveFocus(at);
            focuses.Add(new Focus{at=at,radius=radius});
        }

        public static void RemoveFocus(Transform at) { focuses.RemoveAll(f=>!f.at || f.at==at); }

        /// <summary>Where the focuses of a scene are.</summary>
        internal static void Positions(UnityEngine.SceneManagement.Scene scene,List<Vector3> into)
        {
            var world=scene.GetPhysicsScene();
            foreach(var f in focuses) if(f.at && f.at.gameObject.scene.GetPhysicsScene()==world) into.Add(f.at.position);
        }

        /// <summary>Called by the importer.</summary>
        public void Set(MeshCollider[] all,bool everywhereOn)
        {
            colliders=all; everywhere=everywhereOn; areas=new Rect[all.Length];
            for(int i=0;i<all.Length;i++)
            {   // Buildings keep the city's axes, so only their place counts.
                var box=all[i].sharedMesh.bounds;
                var at=transform.InverseTransformPoint(all[i].transform.TransformPoint(box.center));
                areas[i]=new Rect(at.x-box.extents.x,at.z-box.extents.z,box.size.x,box.size.z);
                all[i].enabled=everywhereOn;
            }
            ready=false;
        }

        void OnEnable() { ready=false; Refresh(); }

        void OnDisable()
        {
            for(int i=0;i<colliders.Length;i++) if(colliders[i]) colliders[i].enabled=false;
            active.Clear(); before.Clear();
        }

        void FixedUpdate() => Step(false);

        /// <summary>Updates the colliders now instead of at the next physics step, for example right after a player spawns
        /// or teleports.</summary>
        public void Refresh() => Step(true);

        /// <summary>Refresh for every loaded city.</summary>
        public static void RefreshAll()
        {
            foreach(var city in FindObjectsByType<CityColliders>(FindObjectsSortMode.None)) city.Refresh();
        }

        void Step(bool force)
        {
            if(!ready) Build();
            if(everywhere!=wasEverywhere)
            {
                active.Clear(); before.Clear(); wasEverywhere=everywhere;
                foreach(var c in colliders) if(c) c.enabled=everywhere;
            }
            if(everywhere) return;
            Look();
            if(now.Count==0 || !force && !Moved()) return;   // nobody to follow, for example between two cameras: keep what is on
            before.Clear(); before.AddRange(now);
            for(int k=active.Count-1;k>=0;k--)
            {
                int i=active[k];
                if(colliders[i] && Near(areas[i],margin)) continue;
                if(colliders[i]) colliders[i].enabled=false;
                active[k]=active[active.Count-1]; active.RemoveAt(active.Count-1);
            }
            foreach(var f in now)
            {
                var low=At(f.x-f.z,f.y-f.z); var high=At(f.x+f.z,f.y+f.z);
                for(int z=low.y;z<=high.y;z++) for(int x=low.x;x<=high.x;x++)
                {
                    if(!cells.TryGetValue(new Vector2Int(x,z),out var list)) continue;
                    foreach(int i in list)
                    {
                        var c=colliders[i];
                        if(!c || c.enabled || Distance(areas[i],f)>f.z) continue;
                        c.enabled=true; active.Add(i);
                    }
                }
            }
        }

        /// <summary>Collects the focuses of this physics scene: x and z in local space, and the radius.</summary>
        void Look()
        {
            now.Clear();
            var world=gameObject.scene.GetPhysicsScene();
            for(int k=focuses.Count-1;k>=0;k--)
            {
                var f=focuses[k];
                if(!f.at) { focuses.RemoveAt(k); continue; }
                if(f.at.gameObject.scene.GetPhysicsScene()==world) Add(f.at.position,f.radius);
            }
            if(now.Count>0 || !useMainCamera) return;
            var camera=Camera.main;
            if(camera) Add(camera.transform.position,0);
        }

        void Add(Vector3 position,float distance)
        {
            var p=transform.InverseTransformPoint(position);   // local, so a scene that is moved back to the origin changes nothing
            now.Add(new Vector3(p.x,p.z,distance>0?distance:radius));
        }

        bool Moved()
        {
            if(now.Count!=before.Count) return true;
            float step=margin/4;
            for(int k=0;k<now.Count;k++)
                if(now[k].z!=before[k].z || ((Vector2)now[k]-(Vector2)before[k]).sqrMagnitude>step*step) return true;
            return false;
        }

        bool Near(Rect area,float extra)
        {
            foreach(var f in now) if(Distance(area,f)<=f.z+extra) return true;
            return false;
        }

        static float Distance(Rect area,Vector3 p)
        {
            float x=Mathf.Max(area.xMin-p.x,0,p.x-area.xMax), z=Mathf.Max(area.yMin-p.y,0,p.y-area.yMax);
            return Mathf.Sqrt(x*x+z*z);
        }

        static Vector2Int At(float x,float z) => new Vector2Int(Mathf.FloorToInt(x/Cell),Mathf.FloorToInt(z/Cell));

        void Build()
        {
            cells.Clear(); active.Clear(); before.Clear();
            for(int i=0;i<colliders.Length;i++)
            {
                if(colliders[i]) colliders[i].enabled=everywhere;
                var low=At(areas[i].xMin,areas[i].yMin); var high=At(areas[i].xMax,areas[i].yMax);
                for(int z=low.y;z<=high.y;z++) for(int x=low.x;x<=high.x;x++)
                {
                    var cell=new Vector2Int(x,z);
                    if(!cells.TryGetValue(cell,out var list)) cells[cell]=list=new List<int>();
                    list.Add(i);
                }
            }
            wasEverywhere=everywhere; ready=true;
        }
    }
}
