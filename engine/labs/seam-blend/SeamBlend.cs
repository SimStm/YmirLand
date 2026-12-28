using System.Collections.Generic; using UnityEngine; using UnityEngine.Rendering; using UnityEngine.Rendering.Universal; using UnityEngine.Rendering.RenderGraphModule; using UnityEngine.Experimental.Rendering;
/// Marks the meshes of this object: where they touch something else, the two pictures melt into each other. Prototype, URP.
[ExecuteAlways] public class SeamBlend : MonoBehaviour
{
    [Range(.02f, 1)] public float width = .25f; public static bool on = true; public static float ragged = .7f; public static int show;
    static readonly List<SeamBlend> all = new(); static Pass pass; Renderer[] parts; float size;
    void OnEnable() { parts = GetComponentsInChildren<Renderer>(); size = 0; foreach (var r in parts) size = Mathf.Max(size, Middle(Vector3.Scale(r.localBounds.size, r.transform.lossyScale))); all.Add(this); if (all.Count == 1) RenderPipelineManager.beginCameraRendering += Add; }
    void OnDisable() { all.Remove(this); if (all.Count == 0) RenderPipelineManager.beginCameraRendering -= Add; }
    // A blend wider than the object itself would wash it out: the middle side of its box is the thickness of a post and the breadth of a slab.
    static float Middle(Vector3 v) { v = new Vector3(Mathf.Abs(v.x), Mathf.Abs(v.y), Mathf.Abs(v.z)); return v.x + v.y + v.z - Mathf.Max(v.x, v.y, v.z) - Mathf.Min(v.x, v.y, v.z); }
    static void Add(ScriptableRenderContext _, Camera c)
    {
        if (!on || c.cameraType == CameraType.Preview || !(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset)) return;
        pass ??= new Pass(); if (pass.Ready) c.GetUniversalAdditionalCameraData().scriptableRenderer.EnqueuePass(pass);
    }
    class Pass : ScriptableRenderPass
    {
        static readonly int Id = Shader.PropertyToID("_SeamId"), Width = Shader.PropertyToID("_SeamWidth"), Ids = Shader.PropertyToID("_SeamIds"), Set = Shader.PropertyToID("_SeamSet"), Tiles = Shader.PropertyToID("_SeamTiles"), Near = Shader.PropertyToID("_SeamNear"), Source = Shader.PropertyToID("_SeamSource");
        Material mat; public bool Ready => mat || (mat = Shader.Find("Hidden/SeamBlend") is { } s ? new Material(s) { hideFlags = HideFlags.HideAndDontSave } : null);
        class Data { public Material mat; public TextureHandle source, ids, tiles, near; public bool many; public int pass, points; public Plane[] planes; public Vector4 set; }
        public Pass() { renderPassEvent = RenderPassEvent.AfterRenderingSkybox; ConfigureInput(ScriptableRenderPassInput.Depth); }
        static void Draw(Data x, RasterGraphContext c)
        {
            CoreUtils.SetKeyword(c.cmd, "SEAM_MS", x.many); c.cmd.SetGlobalVector(Set, x.set); if (x.ids.IsValid()) c.cmd.SetGlobalTexture(Ids, x.ids); if (x.tiles.IsValid()) c.cmd.SetGlobalTexture(Tiles, x.tiles);
            if (x.near.IsValid()) c.cmd.SetGlobalTexture(Near, x.near); if (x.source.IsValid()) c.cmd.SetGlobalTexture(Source, x.source); c.cmd.DrawProcedural(Matrix4x4.identity, x.mat, x.pass, MeshTopology.Triangles, x.points);
        }
        public override void RecordRenderGraph(RenderGraph graph, ContextContainer frame)
        {
            var r = frame.Get<UniversalResourceData>(); var cam = frame.Get<UniversalCameraData>(); if (r.isActiveTargetBackBuffer) return; var d = cam.cameraTargetDescriptor; var none = TextureHandle.nullHandle;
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
                            if (!set) { c.cmd.SetGlobalFloat(Id, n / 255f); c.cmd.SetGlobalFloat(Width, Mathf.Min(s.width, .4f * s.size)); set = true; }
                            for (int k = 0; k < q.sharedMaterials.Length; k++) c.cmd.DrawRenderer(q, x.mat, k, 0);
                        }
                    }
                });
            }
            // The reach of a seam is at most a third of the height of the screen; the steps of the spread halve from there.
            float most = Mathf.Min(d.height * .35f, 800); int first = 1; while (2 * first - 1 < most / 2) first *= 2; var set = new Vector4(ragged, show, most, 0);
            void Add(string name, int pass, TextureHandle to, int points, float step, TextureHandle near, TextureHandle tile, TextureHandle source, bool depth)
            {
                using var b = graph.AddRasterRenderPass<Data>(name, out var p); p.mat = mat; p.pass = pass; p.points = points; p.many = many; p.set = set; p.set.w = step; p.ids = p.near = p.tiles = p.source = none;
                if (depth) { b.UseTexture(p.ids = ids); b.UseTexture(r.cameraDepthTexture); } if (near.IsValid()) b.UseTexture(p.near = near); if (tile.IsValid()) b.UseTexture(p.tiles = tile); if (source.IsValid()) b.UseTexture(p.source = source);
                b.SetRenderAttachment(to, 0); b.AllowGlobalStateModification(true); b.SetRenderFunc((Data x, RasterGraphContext c) => Draw(x, c));
            }
            var half = new TextureDesc((d.width + 1) / 2, (d.height + 1) / 2) { format = GraphicsFormat.R16G16B16A16_UInt, clearBuffer = true, clearColor = Color.clear, name = "Seam Near", filterMode = FilterMode.Point }; TextureHandle a = graph.CreateTexture(half), z = graph.CreateTexture(half);
            Add("Seam Find", 1, a, 3, 0, none, none, none, true);
            var small = new TextureDesc((d.width + 15) / 16, (d.height + 15) / 16) { format = GraphicsFormat.R16_SFloat, name = "Seam Tiles", filterMode = FilterMode.Point }; TextureHandle t0 = graph.CreateTexture(small), t1 = graph.CreateTexture(small), tiles = graph.CreateTexture(small); int squares = small.width * small.height * 6;
            Add("Seam Tiles", 2, t0, 3, 0, a, none, none, true); Add("Seam Grow", 3, t1, 3, 1, none, t0, none, false); Add("Seam Grow", 3, tiles, 3, 2, none, t1, none, false);
            for (int k = first; k > 0; k /= 2) { Add("Seam Spread", 4, z, squares, k, a, tiles, none, true); (a, z) = (z, a); }
            // The effect reads a copy and writes only the pixels of a seam: the rest keeps its samples of MSAA.
            var o = graph.GetTextureDesc(r.cameraColor); o.msaaSamples = MSAASamples.None; o.clearBuffer = false; o.name = "Seam Colour"; var copy = graph.CreateTexture(o);
            Add("Seam Copy", 5, copy, squares, 0, none, tiles, r.cameraColor, false); Add("Seam Blend", 6, r.cameraColor, squares, 0, a, tiles, copy, true);
        }
    }
}
