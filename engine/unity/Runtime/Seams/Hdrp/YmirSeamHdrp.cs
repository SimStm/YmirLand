using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;
[assembly: UnityEngine.Scripting.AlwaysLinkAssembly]

namespace YmirLand
{
    /// YmirSeam in HDRP: a global custom pass, no volume to add. The frame setting Custom Pass must be on.
    static class YmirSeamHdrp
    {
        static Pass pass;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
#if UNITY_EDITOR
        [UnityEditor.InitializeOnLoadMethod]
#endif
        static void Start() { YmirSeam.Used -= Listen; YmirSeam.Used += Listen; Listen(YmirSeam.Any); }

        static void Listen(bool on)
        {
            if (on == (pass != null)) return;
            if (on) CustomPassVolume.RegisterGlobalCustomPass(CustomPassInjectionPoint.AfterOpaqueAndSky, pass = new Pass { name = "Ymir Seam", targetColorBuffer = CustomPass.TargetBuffer.None, targetDepthBuffer = CustomPass.TargetBuffer.None });
            else { CustomPassVolume.UnregisterGlobalCustomPass(pass); pass = null; }
        }

        class Pass : CustomPass
        {
            protected override void Execute(CustomPassContext x)
            {
                var h = x.hdCamera; if (!YmirSeamDraw.Ready(h.camera)) return; var color = x.cameraColorBuffer.rt; var depth = x.cameraDepthBuffer.rt;
                YmirSeamDraw.Record(x.cmd, new YmirSeamDraw.View
                {
                    camera = h.camera, color = x.cameraColorBuffer, depth = x.cameraDepthBuffer, width = h.actualWidth, height = h.actualHeight, bufferWidth = depth.width, bufferHeight = depth.height,
                    depthSamples = depth.antiAliasing, colorSamples = color.bindTextureMS ? color.antiAliasing : 1, format = color.graphicsFormat, array = TextureXR.useTexArray, projection = h.mainViewConstants.projMatrix
                });
            }
        }
    }
}
