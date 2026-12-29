using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;

namespace YmirLand
{
    /// <summary>Keeps a small map of the ground around the camera, so that meshes can take on its look where they stand on it: Blend with the Ground in
    /// Ymir/Surface, and the node Ymir Ground Contact. One in the scene is enough, for all its terrains. The map is drawn again only when the camera
    /// has gone an eighth of its side, or a terrain changed.</summary>
    [ExecuteAlways, DisallowMultipleComponent, DefaultExecutionOrder(1000), AddComponentMenu("YmirLand/Ymir Ground")]
    public sealed class YmirGround : MonoBehaviour
    {
        public enum Texels { Low=512, Normal=1024, High=2048 }
        [Tooltip("Side of the fine map in metres, with the camera in the middle."), Range(16,128)] public float near=40;
        [Tooltip("Side of the coarse map in metres. Beyond it the ground no longer climbs up the meshes."), Range(64,1024)] public float far=256;
        [Tooltip("Pixels along a side of each map. Normal takes 26 MB of graphics memory, High four times as much.")] public Texels texels=Texels.Normal;
        [Tooltip("What the map follows. Empty: the main camera.")] public Transform follow;
        [SerializeField, HideInInspector] Shader shader; // Kept here so that a build includes it.

        static readonly int Near=Shader.PropertyToID("_YmirGroundNear"), Far=Shader.PropertyToID("_YmirGroundFar"), Color=Shader.PropertyToID("_YmirGroundColor"), Bump=Shader.PropertyToID("_YmirGroundBump"), Height=Shader.PropertyToID("_YmirGroundHeight"),
            Eye=Shader.PropertyToID("_GroundEye"), Size=Shader.PropertyToID("_GroundSize"), At=Shader.PropertyToID("_GroundAt"), Area=Shader.PropertyToID("_GroundArea"), Heights=Shader.PropertyToID("_GroundHeights");
        static readonly string[] Letters={"0","1","2","3","4","5","6","7"};
        static readonly List<Terrain> terrains=new List<Terrain>();
        static YmirGround active;
        readonly RenderTexture[] maps=new RenderTexture[3];
        readonly Vector4[] drawn=new Vector4[2];
        readonly Dictionary<Terrain,Material> looks=new Dictionary<Terrain,Material>();
        readonly RenderTargetIdentifier[] targets=new RenderTargetIdentifier[3];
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
            if(active==this) { active=null; Shader.SetGlobalVector(Far,Vector4.zero); }
        }

        void OnValidate() => Refresh();
        void HeightsChanged(Terrain t,RectInt area,bool synched) => stale=true;
        void PaintChanged(Terrain t,string name,RectInt area,bool synched) => stale=true;

        void Clear()
        {
            for(int i=0;i<3;i++) if(maps[i]) { maps[i].Release(); Kill(maps[i]); maps[i]=null; }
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
            if(active!=this || !shader || !shader.isSupported || SystemInfo.supportedRenderTargetCount<3) return;
            // Which terrains there are and where: a streamer loads them and moves the world.
            Terrain.GetActiveTerrains(terrains); int now=17;
            foreach(var t in terrains) if(t.terrainData) now=now*31+t.GetHashCode()*7+t.transform.position.GetHashCode();
            if(now!=state) { state=now; stale=true; }
            if(!maps[0] || !maps[0].IsCreated() || maps[0].width!=(int)texels) { Clear(); Make(); stale=true; }
            if(stale) { foreach(var m in looks.Values) Kill(m); looks.Clear(); }
            bool any=false;
            for(int level=0;level<2;level++)
            {
                float side=level==0 ? near : Mathf.Max(far,near), step=side/8; // An eighth is a whole number of pixels, in most of the mips too: the map does not crawl when it moves.
                var area=new Vector4((Mathf.Round(eye.x/step)-4)*step,(Mathf.Round(eye.z/step)-4)*step,1/side,1);
                // Between two places the map stays where it was.
                if(!stale && drawn[level].z==area.z && Mathf.Abs(eye.x-drawn[level].x-side/2)<step*.75f && Mathf.Abs(eye.z-drawn[level].y-side/2)<step*.75f) continue;
                drawn[level]=area; any=true; Level(level,area,side,eye);
            }
            if(!any) return;
            stale=false; Shader.SetGlobalVector(Near,drawn[0]); Shader.SetGlobalVector(Far,drawn[1]);
            Shader.SetGlobalTexture(Color,maps[0]); Shader.SetGlobalTexture(Bump,maps[1]); Shader.SetGlobalTexture(Height,maps[2]);
        }

        void Make()
        {
            var formats=new[]{SystemInfo.GetGraphicsFormat(DefaultFormat.LDR),GraphicsFormat.R8G8B8A8_UNorm,GraphicsFormat.R32_SFloat};
            for(int i=0;i<3;i++)
            {
                maps[i]=new RenderTexture(new RenderTextureDescriptor((int)texels,(int)texels,formats[i],0) { dimension=TextureDimension.Tex2DArray, volumeDepth=2, useMipMap=i<2, autoGenerateMips=false }) { name="Ymir Ground "+i, hideFlags=HideFlags.HideAndDontSave, wrapMode=TextureWrapMode.Clamp };
                maps[i].Create();
            }
        }

        void Level(int level,Vector4 area,float side,Vector3 eye)
        {
            if(cmd==null) cmd=new CommandBuffer { name="Ymir Ground" };
            cmd.Clear();
            for(int i=0;i<3;i++) targets[i]=new RenderTargetIdentifier(maps[i],0,CubemapFace.Unknown,level);
            cmd.SetRenderTarget(targets,targets[0],0,CubemapFace.Unknown,level);
            cmd.ClearRenderTarget(false,true,new Color(-1e6f,0,0,0)); // Only the height keeps it: where there is no terrain the ground is far below.
            cmd.SetGlobalVector(Area,area); cmd.SetGlobalVector(Eye,eye);
            foreach(var t in terrains)
            {
                var d=t.terrainData; if(!d) continue;
                Vector3 at=t.transform.position, size=d.size;
                if(at.x>area.x+side || at.z>area.y+side || at.x+size.x<area.x || at.z+size.z<area.y) continue;
                cmd.DrawProcedural(Matrix4x4.identity,Look(t),0,MeshTopology.Triangles,6);
            }
            for(int i=0;i<2;i++) cmd.GenerateMips(maps[i]);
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
