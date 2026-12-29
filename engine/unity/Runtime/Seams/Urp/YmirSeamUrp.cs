using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;
[assembly: UnityEngine.Scripting.AlwaysLinkAssembly]

namespace YmirLand
{
    /// YmirSeam in URP, with the render graph: no Renderer Feature to add.
    static class YmirSeamUrp
    {
        static Pass pass; static bool listening;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
#if UNITY_EDITOR
        [UnityEditor.InitializeOnLoadMethod]
#endif
        static void Start() { YmirSeam.Used -= Listen; YmirSeam.Used += Listen; Listen(YmirSeam.Any); }

        static void Listen(bool on)
        {
            if (on == listening) return; listening = on;
            if (on) RenderPipelineManager.beginCameraRendering += Before; else RenderPipelineManager.beginCameraRendering -= Before;
        }

        static void Before(ScriptableRenderContext _, Camera c)
        {
            if (GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset && YmirSeamDraw.Ready(c)) c.GetUniversalAdditionalCameraData().scriptableRenderer.EnqueuePass(pass ??= new Pass());
        }

        class Pass : ScriptableRenderPass
        {
            class Data { public TextureHandle color, depth, read; public YmirSeamDraw.View view; }

            public Pass() { renderPassEvent = RenderPassEvent.AfterRenderingSkybox; ConfigureInput(ScriptableRenderPassInput.Depth); }

            public override void RecordRenderGraph(RenderGraph graph, ContextContainer frame)
            {
                var r = frame.Get<UniversalResourceData>(); var cam = frame.Get<UniversalCameraData>(); if (r.isActiveTargetBackBuffer) return;
                var d = cam.cameraTargetDescriptor;
                using var b = graph.AddUnsafePass<Data>("Ymir Seam", out var p);
                b.UseTexture(p.color = r.activeColorTexture, AccessFlags.ReadWrite); b.UseTexture(p.depth = r.activeDepthTexture, AccessFlags.ReadWrite); b.UseTexture(p.read = r.cameraDepthTexture); b.AllowPassCulling(false); b.AllowGlobalStateModification(true);
                p.view = new YmirSeamDraw.View { camera = cam.camera, width = d.width, height = d.height, bufferWidth = d.width, bufferHeight = d.height, depthSamples = Mathf.Max(1, d.msaaSamples), colorSamples = 1, format = d.graphicsFormat, projection = GL.GetGPUProjectionMatrix(cam.GetProjectionMatrix(), true) };
                b.SetRenderFunc((Data x, UnsafeGraphContext c) => { x.view.color = x.color; x.view.depth = x.depth; x.view.depthTexture = x.read; YmirSeamDraw.Record(CommandBufferHelpers.GetNativeCommandBuffer(c.cmd), x.view); });
            }
        }
    }
}
