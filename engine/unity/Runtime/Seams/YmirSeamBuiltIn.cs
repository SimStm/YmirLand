#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;

namespace YmirLand
{
    /// YmirSeam in the Built-in pipeline: a CommandBuffer before the transparent meshes. The event of the camera does not fire under URP and HDRP.
    static class YmirSeamBuiltIn
    {
        const CameraEvent When = CameraEvent.BeforeForwardAlpha;
        class Eye { public CommandBuffer cmd; public bool intoTexture, on; public DepthTextureMode depth; }
        static readonly Dictionary<Camera, Eye> eyes = new Dictionary<Camera, Eye>();
        static bool listening;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
#if UNITY_EDITOR
        [UnityEditor.InitializeOnLoadMethod]
#endif
        static void Start() { YmirSeam.Used -= Listen; YmirSeam.Used += Listen; Listen(YmirSeam.Any); }

        static void Listen(bool on)
        {
            if (on == listening) return; listening = on;
            if (on) { Camera.onPreCull += Before; return; }
            Camera.onPreCull -= Before; foreach (var e in eyes) if (e.Key) Off(e.Key, e.Value); eyes.Clear();
        }

        static void Off(Camera c, Eye e)
        {
            if (!e.on) return; e.on = false; c.RemoveCommandBuffer(When, e.cmd); c.forceIntoRenderTexture = e.intoTexture; if ((e.depth & DepthTextureMode.Depth) == 0) c.depthTextureMode &= ~DepthTextureMode.Depth;
        }

        static void Before(Camera c)
        {
            eyes.TryGetValue(c, out var e);
            if (!YmirSeamDraw.Ready(c)) { if (e != null) Off(c, e); return; }
            if (e == null) eyes[c] = e = new Eye { cmd = new CommandBuffer { name = "Ymir Seam" } };
            if (!e.on) { e.on = true; e.intoTexture = c.forceIntoRenderTexture; e.depth = c.depthTextureMode; c.forceIntoRenderTexture = true; c.depthTextureMode |= DepthTextureMode.Depth; c.AddCommandBuffer(When, e.cmd); }
            bool forward = c.actualRenderingPath == RenderingPath.Forward; var to = c.targetTexture; int samples = !forward || !c.allowMSAA ? 1 : to ? to.antiAliasing : Mathf.Max(1, QualitySettings.antiAliasing);
            e.cmd.Clear();
            YmirSeamDraw.Record(e.cmd, new YmirSeamDraw.View
            {
                camera = c, color = BuiltinRenderTextureType.CameraTarget, depth = BuiltinRenderTextureType.CameraTarget, width = c.pixelWidth, height = c.pixelHeight, bufferWidth = c.pixelWidth, bufferHeight = c.pixelHeight,
                depthSamples = samples, colorSamples = 1, format = to && !c.allowHDR ? to.graphicsFormat : SystemInfo.GetGraphicsFormat(c.allowHDR ? DefaultFormat.HDR : DefaultFormat.LDR), projection = GL.GetGPUProjectionMatrix(c.projectionMatrix, true)
            });
        }
    }
}
#endif
