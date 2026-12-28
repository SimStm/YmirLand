using System.Collections.Generic; using UnityEngine; using UnityEngine.Rendering; using UnityEngine.Rendering.Universal; using UnityEngine.Rendering.RenderGraphModule; using UnityEngine.Experimental.Rendering;
/// Marks the meshes of this object: where they touch something else, the two pictures melt into each other. Prototype, URP.
[ExecuteAlways] public class SeamBlend : MonoBehaviour
{
    [Range(.02f, 1)] public float width = .25f; public static bool on = true; public static float ragged = .7f; public static int show;
    static readonly List<SeamBlend> all = new(); static Pass pass; Renderer[] parts;
    void OnEnable() { parts = GetComponentsInChildren<Renderer>(); all.Add(this); if (all.Count == 1) RenderPipelineManager.beginCameraRendering += Add; }
    void OnDisable() { all.Remove(this); if (all.Count == 0) RenderPipelineManager.beginCameraRendering -= Add; }
    static void Add(ScriptableRenderContext _, Camera c)
    {
        if (!on || c.cameraType == CameraType.Preview || !(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset)) return;
        pass ??= new Pass(); if (pass.Ready) c.GetUniversalAdditionalCameraData().scriptableRenderer.EnqueuePass(pass);
    }
    class Pass : ScriptableRenderPass
    {
        static readonly int Id = Shader.PropertyToID("_SeamId"), Width = Shader.PropertyToID("_SeamWidth"), Ids = Shader.PropertyToID("_SeamIds"), Set = Shader.PropertyToID("_SeamSet"), Tiles = Shader.PropertyToID("_SeamTiles"), Source = Shader.PropertyToID("_BlitTexture");
        Material mat; public bool Ready => mat || (mat = Shader.Find("Hidden/SeamBlend") is { } s ? new Material(s) { hideFlags = HideFlags.HideAndDontSave } : null);
        class Data { public Material mat; public TextureHandle source, ids, tiles; public bool many; public int points; public Plane[] planes; public Vector4 set; }
        public Pass() { renderPassEvent = RenderPassEvent.AfterRenderingSkybox; ConfigureInput(ScriptableRenderPassInput.Depth); }
        public override void RecordRenderGraph(RenderGraph graph, ContextContainer frame)
        {
            var r = frame.Get<UniversalResourceData>(); var cam = frame.Get<UniversalCameraData>(); if (r.isActiveTargetBackBuffer) return; var d = cam.cameraTargetDescriptor;
            var t = new TextureDesc(d.width, d.height) { format = GraphicsFormat.R8G8_UNorm, clearBuffer = true, clearColor = Color.clear, name = "Seam Ids", filterMode = FilterMode.Point, msaaSamples = (MSAASamples)Mathf.Max(1, d.msaaSamples) }; t.bindTextureMS = t.msaaSamples != MSAASamples.None; bool many = t.bindTextureMS; var ids = graph.CreateTexture(t);
            using (var b = graph.AddRasterRenderPass<Data>("Seam Ids", out var p))
            {
                p.mat = mat; p.planes = GeometryUtility.CalculateFrustumPlanes(cam.camera); b.SetRenderAttachment(ids, 0); b.SetRenderAttachmentDepth(r.activeDepthTexture, AccessFlags.Read); b.AllowGlobalStateModification(true); b.AllowPassCulling(false);
                b.SetRenderFunc((Data x, RasterGraphContext c) =>
                {
                    int n = 0; foreach (var s in all)
                    {
                        n = n % 250 + 1; bool set = false;
                        foreach (var q in s.parts) if (q && q.enabled && q.gameObject.activeInHierarchy && GeometryUtility.TestPlanesAABB(x.planes, q.bounds))
                        {
                            if (!set) { c.cmd.SetGlobalFloat(Id, n / 255f); c.cmd.SetGlobalFloat(Width, s.width); set = true; }
                            for (int k = 0; k < q.sharedMaterials.Length; k++) c.cmd.DrawRenderer(q, x.mat, k, 0);
                        }
                    }
                });
            }
            // Tiles of 16 pixels that hold a seam, then grown by the reach of the seam: elsewhere the effect ends at once.
            var small = new TextureDesc((d.width + 15) / 16, (d.height + 15) / 16) { format = GraphicsFormat.R16_SFloat, name = "Seam Tiles", filterMode = FilterMode.Point }; var tiles = new TextureHandle[3]; int points = small.width * small.height * 6;
            for (int i = 0; i < 3; i++)
            {
                tiles[i] = graph.CreateTexture(small); using var b = graph.AddRasterRenderPass<Data>("Seam Tiles", out var p); p.mat = mat; p.many = many; p.source = i > 0 ? tiles[i - 1] : ids; p.ids = ids; p.set = new Vector4(i, 0); int pass = i == 0 ? 3 : 4;
                b.UseTexture(p.source); if (i == 0) b.UseTexture(r.cameraDepthTexture); b.SetRenderAttachment(tiles[i], 0); b.AllowGlobalStateModification(true);
                b.SetRenderFunc((Data x, RasterGraphContext c) => { CoreUtils.SetKeyword(c.cmd, "SEAM_MS", x.many); c.cmd.SetGlobalTexture(pass == 3 ? Ids : Tiles, x.source); c.cmd.SetGlobalVector(Set, x.set); c.cmd.DrawProcedural(Matrix4x4.identity, x.mat, pass, MeshTopology.Triangles, 3); });
            }
            // The effect reads a copy and writes only the pixels of a seam: the rest keeps its samples of MSAA.
            var o = graph.GetTextureDesc(r.cameraColor); o.msaaSamples = MSAASamples.None; o.clearBuffer = false; o.name = "Seam Colour"; var copy = graph.CreateTexture(o);
            using (var b = graph.AddRasterRenderPass<Data>("Seam Copy", out var p))
            {
                p.mat = mat; p.source = r.cameraColor; p.tiles = tiles[2]; p.points = points; b.UseTexture(p.tiles); b.UseTexture(p.source); b.SetRenderAttachment(copy, 0); b.AllowGlobalStateModification(true);
                b.SetRenderFunc((Data x, RasterGraphContext c) => { c.cmd.SetGlobalTexture(Tiles, x.tiles); c.cmd.SetGlobalTexture(Source, x.source); c.cmd.DrawProcedural(Matrix4x4.identity, x.mat, 2, MeshTopology.Triangles, x.points); });
            }
            using (var b = graph.AddRasterRenderPass<Data>("Seam Blend", out var p))
            {
                p.mat = mat; p.source = copy; p.ids = ids; p.many = many; p.tiles = tiles[2]; p.points = points; b.UseTexture(p.tiles); p.set = new Vector4(ragged, show, 0, 0); b.UseTexture(copy); b.UseTexture(ids); b.UseTexture(r.cameraDepthTexture); b.SetRenderAttachment(r.cameraColor, 0); b.AllowGlobalStateModification(true);
                b.SetRenderFunc((Data x, RasterGraphContext c) => { CoreUtils.SetKeyword(c.cmd, "SEAM_MS", x.many); c.cmd.SetGlobalTexture(Ids, x.ids); c.cmd.SetGlobalTexture(Tiles, x.tiles); c.cmd.SetGlobalVector(Set, x.set); c.cmd.SetGlobalTexture(Source, x.source); c.cmd.DrawProcedural(Matrix4x4.identity, x.mat, 1, MeshTopology.Triangles, x.points); });
            }
        }
    }
}
