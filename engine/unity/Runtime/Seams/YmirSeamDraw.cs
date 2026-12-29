#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;

namespace YmirLand
{
    /// The drawing of YmirSeam, the same for Built-in, URP and HDRP. Each pipeline only fills in a View, after the solid meshes and the sky and before the transparent ones.
    public static class YmirSeamDraw
    {
        public struct View
        {
            public Camera camera;
            public RenderTargetIdentifier color;           // What is drawn on.
            public RenderTargetIdentifier? depth;          // The depth that hides the meshes. Null: it is compared with _CameraDepthTexture instead.
            public RenderTargetIdentifier? depthTexture;   // Null: the pipeline has already set _CameraDepthTexture.
            public int width, height;                      // The part in use.
            public int bufferWidth, bufferHeight;          // The whole buffer (larger in HDRP).
            public int depthSamples, colorSamples;         // colorSamples above one only if the colour must be read sample by sample.
            public GraphicsFormat format;
            public bool array;                             // HDRP keeps its buffers as arrays.
            public Matrix4x4 projection;                   // Of the GPU, for drawing into a texture, with the jitter of TAA.
        }

        static readonly int Id = Shader.PropertyToID("_SeamId"), Width = Shader.PropertyToID("_SeamWidth"), Ids = Shader.PropertyToID("_SeamIds"), Set = Shader.PropertyToID("_SeamSet"), Size = Shader.PropertyToID("_SeamSize"),
            Tiles = Shader.PropertyToID("_SeamTiles"), Near = Shader.PropertyToID("_SeamNear"), Source = Shader.PropertyToID("_SeamSource"), Copy = Shader.PropertyToID("_SeamCopy"), Depth = Shader.PropertyToID("_CameraDepthTexture"),
            Forward = Shader.PropertyToID("_SeamVP"), Ray = Shader.PropertyToID("_SeamRay"), RayX = Shader.PropertyToID("_SeamRayX"), RayY = Shader.PropertyToID("_SeamRayY"), Far = Shader.PropertyToID("_SeamFar"), Eye = Shader.PropertyToID("_SeamEye"), Z = Shader.PropertyToID("_SeamZ"),
            IdsRT = Shader.PropertyToID("_SeamIdsRT"), NearA = Shader.PropertyToID("_SeamNearA"), NearB = Shader.PropertyToID("_SeamNearB"), FarA = Shader.PropertyToID("_SeamFarA"), FarB = Shader.PropertyToID("_SeamFarB"), TilesA = Shader.PropertyToID("_SeamTilesA"), TilesB = Shader.PropertyToID("_SeamTilesB"), CopyRT = Shader.PropertyToID("_SeamCopyRT");
        static readonly Plane[] planes = new Plane[6];
        static Material mat; static LocalKeyword many, array, sourceMany;

        public static int Stop = 99; // TEST
        /// True if this camera gets the effect.
        public static bool Ready(Camera c)
        {
            if (!YmirSeam.Show || !YmirSeam.Any || c.orthographic || c.stereoEnabled || c.cameraType != CameraType.Game && c.cameraType != CameraType.SceneView) return false;
            if (mat) return true;
            Shader s = null; foreach (var o in YmirSeam.All) if (o.Shader) { s = o.Shader; break; }
            if (!s || !s.isSupported) return false;
            mat = new Material(s) { hideFlags = HideFlags.HideAndDontSave }; many = new LocalKeyword(s, "SEAM_MS"); array = new LocalKeyword(s, "SEAM_ARRAY"); sourceMany = new LocalKeyword(s, "SEAM_SOURCE_MS");
            return true;
        }

        static void Target(CommandBuffer cmd, RenderTargetIdentifier to, int w, int h)
        {
            cmd.SetRenderTarget(to, 0, CubemapFace.Unknown, 0); cmd.SetViewport(new Rect(0, 0, w, h));
        }

        static void Draw(CommandBuffer cmd, int pass, int points) => cmd.DrawProcedural(Matrix4x4.identity, mat, pass, MeshTopology.Triangles, points);

        public static void Record(CommandBuffer cmd, in View v)
        {
            if (Stop == 0) return;
            var c = v.camera; int w = v.width, h = v.height; float near = c.nearClipPlane, far = c.farClipPlane;
            var look = c.worldToCameraMatrix; Vector3 eye = look.inverse.GetColumn(3); look.SetColumn(3, new Vector4(0, 0, 0, 1)); var forward = v.projection * look; // Positions are kept relative to the camera: exact also far from the origin.
            float most = Mathf.Min(h * .35f, 800); int first = 1; while (2 * first - 1 < most / 4) first *= 2;                                                     // The longest reach in pixels; the steps of the spread halve from there.
            var set = new Vector4(YmirSeam.Uneven, Mathf.Max(YmirSeam.Floor - eye.y, -1e6f), most, 0); int points = (w + 15) / 16 * ((h + 15) / 16) * 6;
            cmd.SetKeyword(mat, many, v.depthSamples > 1); cmd.SetKeyword(mat, array, v.array); cmd.SetKeyword(mat, sourceMany, v.colorSamples > 1);
            cmd.SetGlobalMatrix(Forward, forward); cmd.SetGlobalVector(Eye, eye); cmd.SetGlobalVector(Size, new Vector4(w, h, Mathf.Abs(v.projection.m11) * h * .5f, 0));
            cmd.SetGlobalVector(Z, SystemInfo.usesReversedZBuffer ? new Vector4(1 / near - 1 / far, 1 / far) : new Vector4(1 / far - 1 / near, 1 / near));
            // Any point of the screen as a way from the camera, one metre deep.
            var back = forward.inverse; var front = -(Vector3)look.GetRow(2); float down = SystemInfo.graphicsUVStartsAtTop ? 1 : -1;
            Vector3 Way(float x, float y) { var p = back.MultiplyPoint(new Vector3(x, y, .5f)); return p / Vector3.Dot(p, front); }
            Vector3 corner = Way(-1, down); cmd.SetGlobalVector(Ray, corner); cmd.SetGlobalVector(RayX, (Way(1, down) - corner) / w); cmd.SetGlobalVector(RayY, (Way(-1, -down) - corner) / h);
            void Step(float step) { set.w = step; cmd.SetGlobalVector(Set, set); }

            // The number and the width of the mesh in each pixel.
            cmd.GetTemporaryRT(IdsRT, new RenderTextureDescriptor(v.bufferWidth, v.bufferHeight, GraphicsFormat.R8G8_UNorm, 0) { msaaSamples = v.depthSamples, bindMS = v.depthSamples > 1 }, FilterMode.Point);
            if (v.depthTexture.HasValue) cmd.SetGlobalTexture(Depth, v.depthTexture.Value);
            if (v.depth.HasValue) cmd.SetRenderTarget(IdsRT, v.depth.Value, 0, CubemapFace.Unknown, 0); else cmd.SetRenderTarget(IdsRT);
            cmd.SetViewport(new Rect(0, 0, w, h)); cmd.ClearRenderTarget(false, true, Color.clear);
            GeometryUtility.CalculateFrustumPlanes(c, planes); int n = 0;
            foreach (var s in YmirSeam.All)
            {
                n = n % 250 + 1; bool said = false;
                foreach (var p in s.parts)
                {
                    var r = p.renderer; if (!r || !r.enabled || !r.gameObject.activeInHierarchy || (c.cullingMask >> r.gameObject.layer & 1) == 0 || !GeometryUtility.TestPlanesAABB(planes, r.bounds)) continue;
                    if (!said) { cmd.SetGlobalFloat(Id, n / 255f); cmd.SetGlobalFloat(Width, Mathf.Min(s.width, .4f * s.size)); said = true; }
                    foreach (int k in p.solid) cmd.DrawRenderer(r, mat, k, v.depth.HasValue ? 0 : 9);
                }
            }
            cmd.SetGlobalTexture(Ids, IdsRT);

            if (Stop == 1) return;
            // Half size: where two meshes touch.
            int hw = (w + 1) / 2, hh = (h + 1) / 2; var half = new RenderTextureDescriptor(hw, hh, GraphicsFormat.R16G16B16A16_UInt, 0); cmd.GetTemporaryRT(NearA, half, FilterMode.Point); cmd.GetTemporaryRT(NearB, half, FilterMode.Point);
            Step(0); Target(cmd, NearA, hw, hh); Draw(cmd, 1, 3); cmd.SetGlobalTexture(Near, NearA);
            if (Stop == 2) return;
            // The squares of the screen that a blend reaches. All that follows is drawn only there.
            int tw = (w + 15) / 16, th = (h + 15) / 16; var small = new RenderTextureDescriptor(tw, th, GraphicsFormat.R16_SFloat, 0); cmd.GetTemporaryRT(TilesA, small, FilterMode.Point); cmd.GetTemporaryRT(TilesB, small, FilterMode.Point);
            Target(cmd, TilesA, tw, th); Draw(cmd, 2, 3);
            cmd.SetGlobalTexture(Tiles, TilesA); Step(1); Target(cmd, TilesB, tw, th); Draw(cmd, 3, 3);
            cmd.SetGlobalTexture(Tiles, TilesB); Step(2); Target(cmd, TilesA, tw, th); Draw(cmd, 3, 3); cmd.SetGlobalTexture(Tiles, TilesA);
            if (Stop == 3) return;
            // Each pixel learns which contact is the nearest.
            int qw = (w + 3) / 4, qh = (h + 3) / 4; var quarter = new RenderTextureDescriptor(qw, qh, GraphicsFormat.R16G16B16A16_UInt, 0); cmd.GetTemporaryRT(FarA, quarter, FilterMode.Point); cmd.GetTemporaryRT(FarB, quarter, FilterMode.Point); int a = FarA, b = FarB;
            void Fill(int to, int tow, int toh, int pass) { Target(cmd, to, tow, toh); cmd.ClearRenderTarget(false, true, Color.clear); Draw(cmd, pass, points); }
            Fill(a, qw, qh, 4);
            for (int k = first; k > 0; k /= 2) { cmd.SetGlobalTexture(Near, a); Step(k); Fill(b, qw, qh, 5); (a, b) = (b, a); }
            cmd.SetGlobalTexture(Far, a); cmd.SetGlobalTexture(Near, NearA); Fill(NearB, hw, hh, 6); cmd.SetGlobalTexture(Near, NearB);
            if (Stop == 4) return;
            // The blend reads a copy and writes only the pixels beside a contact.
            cmd.GetTemporaryRT(CopyRT, new RenderTextureDescriptor(w, h, v.format, 0), FilterMode.Bilinear); cmd.SetGlobalTexture(Source, v.color); Target(cmd, CopyRT, w, h); Draw(cmd, 7, points);
            if (Stop == 5) return;
            cmd.SetGlobalTexture(Copy, CopyRT); Target(cmd, v.color, w, h); Draw(cmd, 8, points);
            foreach (int t in new[] { IdsRT, NearA, NearB, FarA, FarB, TilesA, TilesB, CopyRT }) cmd.ReleaseTemporaryRT(t);
        }
    }
}
#endif
