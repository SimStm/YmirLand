using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;

namespace YmirLand
{
    /// <summary>Keeps a small map of the ground around the camera, so that meshes can take on its look where they stand on it: Blend with the Ground in
    /// Ymir/Surface, and the node Ymir Ground Contact. One in the scene is enough, for all its terrains. The map is drawn again only when the camera
    /// has gone an eighth of its side, or a terrain changed. The textures of the layers are the ones of the terrain: they take no more memory.</summary>
    [ExecuteAlways, DisallowMultipleComponent, DefaultExecutionOrder(1000), AddComponentMenu("YmirLand/Ymir Ground")]
    public sealed class YmirGround : MonoBehaviour
    {
        public enum Texels { Low=512, Normal=1024, High=2048 }
        [Tooltip("Side of the map in metres, with the camera in the middle. Beyond it the ground does not climb up the meshes."), Range(32,1024)] public float side=256;
        [Tooltip("Pixels along a side of the map. Normal takes 20 MB of graphics memory, High four times as much.")] public Texels texels=Texels.Normal;
        [Tooltip("What the map follows. Empty: the main camera.")] public Transform follow;
        [SerializeField, HideInInspector] Shader shader; // Kept here so that a build includes it.

        static readonly int Place=Shader.PropertyToID("_YmirGroundArea"), Tile=Shader.PropertyToID("_YmirGroundTile"), Tint=Shader.PropertyToID("_YmirGroundTint"), Remap=Shader.PropertyToID("_YmirGroundRemap"), Offset=Shader.PropertyToID("_YmirGroundOffset"), Kind=Shader.PropertyToID("_YmirGroundLook"),
            Eye=Shader.PropertyToID("_GroundEye"), Size=Shader.PropertyToID("_GroundSize"), At=Shader.PropertyToID("_GroundAt"), Area=Shader.PropertyToID("_GroundArea"), Heights=Shader.PropertyToID("_GroundHeights"), SlotA=Shader.PropertyToID("_GroundSlotA"), SlotB=Shader.PropertyToID("_GroundSlotB");
        static readonly string[] Names={"_YmirGroundColor","_YmirGroundLow","_YmirGroundHigh","_YmirGroundHeight"};
        static readonly string[] Letters={"0","1","2","3","4","5","6","7"};
        static readonly List<Terrain> terrains=new List<Terrain>();
        static YmirGround active;
        readonly RenderTexture[] maps=new RenderTexture[4];
        readonly List<TerrainLayer> layers=new List<TerrainLayer>(); // The up to eight that meshes can read, those of the nearest terrains first.
        readonly Vector4[] tile=new Vector4[8], tint=new Vector4[8], remap=new Vector4[8], offset=new Vector4[8], kind=new Vector4[8];
        Vector4 drawn;
        readonly Dictionary<Terrain,Material> looks=new Dictionary<Terrain,Material>();
        readonly RenderTargetIdentifier[] targets=new RenderTargetIdentifier[4];
        CommandBuffer cmd; int state; bool stale;

        void OnEnable()
        {
#if UNITY_EDITOR
            if(!shader) shader=Shader.Find("Hidden/YmirLand/Ground");
            UnityEditor.EditorApplication.update+=InEditor;
#endif
            active=this; stale=true;
            TerrainCallbacks.heightmapChanged+=HeightsChanged; TerrainCallbacks.textureChanged+=PaintChanged;
        }

        void OnDisable()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.update-=InEditor;
#endif
            TerrainCallbacks.heightmapChanged-=HeightsChanged; TerrainCallbacks.textureChanged-=PaintChanged;
            Clear(); cmd?.Release(); cmd=null;
            if(active==this) { active=null; Shader.SetGlobalVector(Place,Vector4.zero); }
        }

        void OnValidate() => Refresh();
        void HeightsChanged(Terrain t,RectInt area,bool synched) => stale=true;
        void PaintChanged(Terrain t,string name,RectInt area,bool synched) => stale=true;

        void Clear()
        {
            for(int i=0;i<4;i++) if(maps[i]) { maps[i].Release(); Kill(maps[i]); maps[i]=null; }
            foreach(var m in looks.Values) Kill(m);
            looks.Clear();
        }
        static void Kill(Object o) { if(Application.isPlaying) Destroy(o); else DestroyImmediate(o); }

        /// <summary>Draws the map again in the next frame. Call it after changing layers or the material of a terrain from a script.</summary>
        public void Refresh() => stale=true;

        void LateUpdate() { if(Application.isPlaying) Follow(); }

        void Follow()
        {
            var eye=follow; if(!eye) { var c=Camera.main; if(c) eye=c.transform; }
            if(eye) Draw(eye.position);
        }

#if UNITY_EDITOR
        double next;
        void InEditor()
        {
            if(Application.isPlaying || Application.isBatchMode) return;
            // Nobody tells when a layer or a material is edited.
            if(UnityEditor.EditorApplication.timeSinceStartup>next) { next=UnityEditor.EditorApplication.timeSinceStartup+1; int now=Edited(); if(now!=edited) { edited=now; stale=true; } }
            var view=UnityEditor.SceneView.lastActiveSceneView;
            if(view && view.camera) Draw(view.camera.transform.position);
        }
        int edited;
        static int Edited()
        {
            int sum=0; Terrain.GetActiveTerrains(terrains);
            foreach(var t in terrains)
            {
                if(t.materialTemplate) sum=sum*31+t.materialTemplate.ComputeCRC();
                if(t.terrainData) foreach(var l in t.terrainData.terrainLayers) if(l) sum=sum*31+UnityEditor.EditorUtility.GetDirtyCount(l);
            }
            return sum;
        }
#endif

        /// <summary>Brings the map to a place, if it is not there yet.</summary>
        public void Draw(Vector3 eye)
        {
            if(active!=this || !shader || !shader.isSupported || SystemInfo.supportedRenderTargetCount<4) return;
            // Which terrains there are and where: a streamer loads them and moves the world.
            Terrain.GetActiveTerrains(terrains); int now=17;
            foreach(var t in terrains) if(t.terrainData) now=now*31+t.GetHashCode()*7+t.transform.position.GetHashCode();
            if(now!=state) { state=now; stale=true; }
            if(!maps[0] || !maps[0].IsCreated() || maps[0].width!=(int)texels) { Clear(); Make(); stale=true; }
            if(stale) { foreach(var m in looks.Values) Kill(m); looks.Clear(); }
            float step=side/8; // An eighth is a whole number of pixels, in most of the mips too: the map does not crawl when it moves.
            // Between two places the map stays where it was.
            if(!stale && Mathf.Abs(eye.x-drawn.x-side/2)<step*.75f && Mathf.Abs(eye.z-drawn.y-side/2)<step*.75f) return;
            stale=false; drawn=new Vector4((Mathf.Round(eye.x/step)-4)*step,(Mathf.Round(eye.z/step)-4)*step,1/side,1f/(int)texels);
            Choose(eye); Map(eye); Shader.SetGlobalVector(Place,drawn); for(int i=0;i<4;i++) Shader.SetGlobalTexture(Names[i],maps[i]);
        }

        static float Away(Terrain t,Vector3 eye) { Vector3 a=t.transform.position, s=t.terrainData ? t.terrainData.size : Vector3.zero; float x=Mathf.Max(a.x-eye.x,0,eye.x-a.x-s.x), z=Mathf.Max(a.z-eye.z,0,eye.z-a.z-s.z); return x*x+z*z; }

        // Which layers the meshes can read, and their textures.
        void Choose(Vector3 eye)
        {
            layers.Clear(); terrains.Sort((a,b)=>Away(a,eye).CompareTo(Away(b,eye)));
            foreach(var t in terrains)
            {
                if(!t.terrainData) continue; var at=t.transform.position; var all=t.terrainData.terrainLayers;
                for(int k=0;k<Mathf.Min(8,all.Length) && layers.Count<8;k++)
                {
                    var l=all[k]; if(!l || layers.Contains(l)) continue; int i=layers.Count; layers.Add(l); Vector2 one=new Vector2(1/l.tileSize.x,1/l.tileSize.y); string n=Letters[i];
                    tile[i]=new Vector4(one.x,one.y,Mathf.Repeat((l.tileOffset.x-at.x)*one.x,1),Mathf.Repeat((l.tileOffset.y-at.z)*one.y,1)); tint[i]=l.diffuseRemapMax-l.diffuseRemapMin; offset[i]=l.maskMapRemapMin; remap[i]=l.maskMapRemapMax-l.maskMapRemapMin; kind[i]=new Vector4(l.metallic,l.smoothness,l.normalScale,l.maskMapTexture ? 1 : 0);
                    Shader.SetGlobalTexture("_YmirGroundSplat"+n,l.diffuseTexture ? l.diffuseTexture : Texture2D.grayTexture); Shader.SetGlobalTexture("_YmirGroundNormal"+n,l.normalMapTexture ? l.normalMapTexture : Texture2D.normalTexture); Shader.SetGlobalTexture("_YmirGroundMask"+n,l.maskMapTexture ? l.maskMapTexture : Texture2D.grayTexture);
                }
            }
            Shader.SetGlobalVectorArray(Tile,tile); Shader.SetGlobalVectorArray(Tint,tint); Shader.SetGlobalVectorArray(Remap,remap); Shader.SetGlobalVectorArray(Offset,offset); Shader.SetGlobalVectorArray(Kind,kind);
        }

        void Make()
        {
            var formats=new[]{SystemInfo.GetGraphicsFormat(DefaultFormat.LDR),GraphicsFormat.R8G8B8A8_UNorm,GraphicsFormat.R8G8B8A8_UNorm,GraphicsFormat.R32_SFloat};
            for(int i=0;i<4;i++)
            {
                maps[i]=new RenderTexture(new RenderTextureDescriptor((int)texels,(int)texels,formats[i],0) { useMipMap=i<3, autoGenerateMips=false }) { name="Ymir Ground "+i, hideFlags=HideFlags.HideAndDontSave, wrapMode=TextureWrapMode.Clamp };
                maps[i].Create();
            }
        }

        void Map(Vector3 eye)
        {
            if(cmd==null) cmd=new CommandBuffer { name="Ymir Ground" };
            cmd.Clear();
            for(int i=0;i<4;i++) targets[i]=maps[i];
            cmd.SetRenderTarget(targets,targets[0]);
            cmd.ClearRenderTarget(false,true,new Color(-1e6f,0,0,0)); // Only the height keeps it: where there is no terrain the ground is far below.
            cmd.SetGlobalVector(Area,drawn); cmd.SetGlobalVector(Eye,eye);
            foreach(var t in terrains)
            {
                var d=t.terrainData; if(!d) continue;
                Vector3 at=t.transform.position, size=d.size;
                if(at.x>drawn.x+side || at.z>drawn.y+side || at.x+size.x<drawn.x || at.z+size.z<drawn.y) continue;
                var m=Look(t); Vector4 a=-Vector4.one, b=a; var all=d.terrainLayers; for(int k=0;k<Mathf.Min(8,all.Length);k++) { int slot=layers.IndexOf(all[k]); if(k<4) a[k]=slot; else b[k-4]=slot; }
                m.SetVector(SlotA,a); m.SetVector(SlotB,b); cmd.DrawProcedural(Matrix4x4.identity,m,0,MeshTopology.Triangles,6);
            }
            for(int i=0;i<3;i++) cmd.GenerateMips(maps[i]);
            Graphics.ExecuteCommandBuffer(cmd);
        }

        Material Look(Terrain t)
        {
            if(looks.TryGetValue(t,out var m) && m) return m;
            m=looks[t]=new Material(shader) { hideFlags=HideFlags.HideAndDontSave }; var d=t.terrainData; var own=t.materialTemplate;
            if(own && own.shader && own.shader.name=="Ymir/Terrain") { m.CopyPropertiesFromMaterial(own); m.shaderKeywords=null; }
            m.SetVector(Size,d.size); m.SetVector(At,t.transform.position); m.SetTexture(Heights,d.heightmapTexture);
            var paint=d.alphamapTextures; var layers=d.terrainLayers;
            for(int i=0;i<2;i++) m.SetTexture("_Control"+Letters[i],i<paint.Length ? paint[i] : i==0 ? Texture2D.redTexture : Texture2D.blackTexture);
            for(int i=0;i<Mathf.Min(8,layers.Length);i++)
            {
                var l=layers[i]; if(!l) continue; string n=Letters[i];
                m.SetTexture("_Splat"+n,l.diffuseTexture); m.SetTexture("_Normal"+n,l.normalMapTexture); m.SetTexture("_Mask"+n,l.maskMapTexture);
                m.SetVector("_Splat"+n+"_ST",new Vector4(d.size.x/l.tileSize.x,d.size.z/l.tileSize.y,l.tileOffset.x/l.tileSize.x,l.tileOffset.y/l.tileSize.y));
                m.SetVector("_DiffuseRemapScale"+n,l.diffuseRemapMax-l.diffuseRemapMin); m.SetVector("_MaskMapRemapOffset"+n,l.maskMapRemapMin); m.SetVector("_MaskMapRemapScale"+n,l.maskMapRemapMax-l.maskMapRemapMin);
                m.SetFloat("_Metallic"+n,l.metallic); m.SetFloat("_Smoothness"+n,l.smoothness); m.SetFloat("_NormalScale"+n,l.normalScale); m.SetFloat("_LayerHasMask"+n,l.maskMapTexture ? 1 : 0);
            }
            return m;
        }
    }
}
