using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering; using UnityEngine.Rendering.Universal;
/// Which part makes a dark corner blink while the camera moves: the effect, the shadow, or both? The same path is drawn with each part on and off.
public static class SeamFlick
{
    static readonly (string name, Vector3 eye, Vector3 turn)[] Views = { ("owner", new(-1.31f, 1.33f, -1.43f), new(43, 8.8f, 0)), ("meet", new(-1.6f, .9f, -1.1f), new(30, 15, 0)), ("side", new(1, .8f, -1.6f), new(24, 10, 0)), ("low", new(-1, .8f, -3), new(12, 5, 0)) };
    static void Raw(string path, RenderTexture rt, TextureFormat f) { var t = new Texture2D(rt.width, rt.height, f, false, f != TextureFormat.RGBA32); RenderTexture.active = rt; t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); RenderTexture.active = null; File.WriteAllBytes(path, t.GetRawTextureData()); Object.DestroyImmediate(t); }
    public static void Batch() { EditorSceneManager.OpenScene("Assets/MeshBlendLab/Seams.unity"); Run(4); }
    public static void Run(int aa, int w = 1280, int h = 720, int steps = 12)
    {
        var asset = (UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline; float far = asset.shadowDistance; int cuts = asset.shadowCascadeCount; var sun = Object.FindFirstObjectByType<Light>(); var kind = sun.shadows; bool was = SeamBlend.on, async = ShaderUtil.allowAsyncCompilation; ShaderUtil.allowAsyncCompilation = false;
        var dir = "Captures/flick/"; Directory.CreateDirectory(dir); var c = new GameObject("Eye") { hideFlags = HideFlags.HideAndDontSave }.AddComponent<Camera>(); c.fieldOfView = 60; c.nearClipPlane = .05f; c.farClipPlane = 200; var place = new Material(Shader.Find("Hidden/SeamPlace")); var info = new System.Text.StringBuilder(w + " " + h + " " + steps + "\n");
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = aa }; var one = new RenderTexture(w, h, 24, RenderTextureFormat.ARGBFloat, RenderTextureReadWrite.Linear); c.targetTexture = rt; var parts = Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None).Where(r => r.enabled).ToArray();
        try
        {
            foreach (var v in Views) foreach (bool turn in new[] { false, true }) for (int i = 0; i < steps; i++)
            {
                c.transform.eulerAngles = v.turn + (turn ? new Vector3(0, .6f * i, 0) : Vector3.zero); c.transform.position = v.eye + (turn ? Vector3.zero : Quaternion.Euler(v.turn) * new Vector3(.015f * i, 0, .01f * i)); string n = v.name + (turn ? "Turn" : "Walk");
                var vp = GL.GetGPUProjectionMatrix(c.projectionMatrix, true) * c.worldToCameraMatrix; info.AppendLine(n + " " + i + " " + string.Join(" ", Enumerable.Range(0, 16).Select(k => vp[k / 4, k % 4].ToString("R", System.Globalization.CultureInfo.InvariantCulture))));
                var b = new CommandBuffer(); b.SetRenderTarget(one); b.ClearRenderTarget(true, true, Color.clear); b.SetGlobalMatrix("_SeamVP", vp); foreach (var r in parts) for (int k = 0; k < r.sharedMaterials.Length; k++) b.DrawRenderer(r, place, k, 0); Graphics.ExecuteCommandBuffer(b); b.Release(); Raw(dir + n + "_" + i + "_place.float", one, TextureFormat.RGBAFloat);
                foreach (var (tag, on, shadow, near) in new[] { ("fx0_sh0", false, false, false), ("fx1_sh0", true, false, false), ("fx0_sh1", false, true, false), ("fx1_sh1", true, true, false), ("fx1_sh2", true, true, true) })
                {
                    sun.shadows = shadow ? kind : LightShadows.None; asset.shadowDistance = near ? 30 : far; asset.shadowCascadeCount = near ? 4 : cuts; SeamBlend.on = on; for (int k = 0; k < (i == 0 ? 3 : 1); k++) c.Render(); Raw(dir + n + "_" + i + "_" + tag + ".rgba", rt, TextureFormat.RGBA32);
                }
            }
        }
        finally { sun.shadows = kind; asset.shadowDistance = far; asset.shadowCascadeCount = cuts; SeamBlend.on = was; ShaderUtil.allowAsyncCompilation = async; c.targetTexture = null; rt.Release(); one.Release(); Object.DestroyImmediate(c.gameObject); Object.DestroyImmediate(place); }
        File.WriteAllText(dir + "info.txt", info.ToString()); Debug.Log("SEAM_ done " + sun.name + " " + far + " m " + cuts + " cuts, map " + asset.mainLightShadowmapResolution);
    }
}
