using System.IO; using System.Linq; using UnityEditor; using UnityEngine; using UnityEngine.Rendering; using UnityEngine.Rendering.Universal; using System.Reflection;
/// Moves a camera sideways in small steps and saves the picture and the position in the world of every pixel: a point of a surface must keep its colour while the camera moves.
public static class SeamMotion
{
    public static readonly (string name, Vector3 eye, Vector3 turn)[] Views = { ("owner", new Vector3(-1.31f, 1.33f, -1.43f), new Vector3(43, 8.8f, 0)), ("close", new Vector3(-.75f, .55f, -1.25f), new Vector3(35, 10, 0)), ("low", new Vector3(-1, .8f, -3), new Vector3(12, 5, 0)), ("corner", new Vector3(5.2f, 1.3f, -1.6f), new Vector3(28, 8, 0)), ("front", new Vector3(-1, .8f, -3), new Vector3(12, 5, 0)), ("post", new Vector3(-.9f, .8f, -2.9f), new Vector3(30, 5, 0)) };
    static void Raw(string path, RenderTexture rt, TextureFormat f)
    {
        var t = new Texture2D(rt.width, rt.height, f, false, true); RenderTexture.active = rt; t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); RenderTexture.active = null; File.WriteAllBytes(path, t.GetRawTextureData()); Object.DestroyImmediate(t);
    }
    // TAA adds up one picture per frame, and the Editor in the background stays in one frame: this tells URP that the test camera is in a new one.
    static void NewFrame(UniversalAdditionalCameraData c, int n)
    {
        const BindingFlags All = BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance; object Get(object o, string k) => o.GetType().GetField(k, All) is { } f ? f.GetValue(o) : o.GetType().GetProperty(k, All).GetValue(o);
        var set = typeof(UniversalAdditionalCameraData).GetField("m_TaaSettings", All); object s = set.GetValue(c); s.GetType().GetField("jitterFrameCountOffset", All).SetValue(s, n); set.SetValue(c, s); if (n == 0) return;
        ((int[])Get(Get(c, "motionVectorsPersistentData"), "m_LastFrameIndex"))[0] = -2; var h = Get(c, "historyManager"); foreach (var m in h.GetType().GetMethods(All)) if (m.Name == "GetHistoryForWrite") { var taa = m.MakeGenericMethod(typeof(TaaHistory)).Invoke(h, null); if (taa != null) ((int[])Get(taa, "m_TaaAccumulationVersions"))[0] = -2; }
    }
    public static string Run(string tag, int aa = 1, int w = 1280, int h = 720, int steps = 4, float step = .02f, AntialiasingMode post = AntialiasingMode.None)
    {
        bool taa = post == AntialiasingMode.TemporalAntiAliasing; int shot = 0;
        // Without the data of post processing in the renderer FXAA, SMAA and TAA do nothing: it is lent for the time of the test, in memory only.
        const BindingFlags Hidden = BindingFlags.NonPublic | BindingFlags.Static | BindingFlags.Instance; var asset = (UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline; var lent = ((ScriptableRendererData[])typeof(UniversalRenderPipelineAsset).GetField("m_RendererDataList", Hidden).GetValue(asset)).OfType<UniversalRendererData>().Where(d => post != AntialiasingMode.None && !d.postProcessData).ToArray();
        foreach (var d in lent) { d.postProcessData = (PostProcessData)typeof(PostProcessData).GetMethod("GetDefaultPostProcessData", Hidden).Invoke(null, null); d.SetDirty(); }
        var dir = "Captures/motion/" + tag + "/"; Directory.CreateDirectory(dir); bool async = ShaderUtil.allowAsyncCompilation, was = SeamBlend.on; ShaderUtil.allowAsyncCompilation = false; var c = new GameObject("Eye") { hideFlags = HideFlags.HideAndDontSave }.AddComponent<Camera>(); c.fieldOfView = 60; c.nearClipPlane = .05f; c.farClipPlane = 200; c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = new Color(.62f, .74f, .86f);
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGBHalf, RenderTextureReadWrite.Linear) { antiAliasing = aa }; var one = new RenderTexture(w, h, 24, RenderTextureFormat.ARGBFloat, RenderTextureReadWrite.Linear); c.targetTexture = rt; var more = c.GetUniversalAdditionalCameraData();
        if (post != AntialiasingMode.None) { more.renderPostProcessing = true; more.antialiasing = post; } var place = new Material(Shader.Find("Hidden/SeamPlace")); GameObject Pole(float x, Color k) { var g = GameObject.CreatePrimitive(PrimitiveType.Cylinder); g.hideFlags = HideFlags.HideAndDontSave; g.transform.position = new Vector3(x, 1.4f, -1.9f); g.transform.localScale = new Vector3(.12f, 1.2f, .12f); g.GetComponent<Renderer>().sharedMaterial = new Material(Shader.Find("Universal Render Pipeline/Lit")) { color = k }; g.SetActive(false); return g; }
        var poles = new[] { Pole(-1.05f, Color.red), Pole(-.45f, Color.blue) }; poles[1].AddComponent<SeamBlend>().width = .3f; // "front": they hang in the air, so neither may bleed into what is behind; one is not marked, the other is. "post": they stand in the ground.
        var parts = Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None).Where(r => r.enabled).ToArray(); var info = new System.Text.StringBuilder();
        try
        {
            foreach (var v in Views) for (int i = 0; i < steps; i++)
            {
                bool stand = v.name == "post", front = v.name == "front" || stand; foreach (var g in poles) { g.transform.position = new Vector3(g.transform.position.x, stand ? .6f : 1.4f, -1.9f); } poles[1].GetComponent<SeamBlend>().width = stand ? .1f : .3f; var seen = front ? parts.Concat(poles.Select(g => g.GetComponent<Renderer>())) : parts;
                c.transform.eulerAngles = v.turn; c.transform.position = v.eye + c.transform.right * (step * i); var vp = GL.GetGPUProjectionMatrix(c.projectionMatrix, true) * c.worldToCameraMatrix;
                foreach (bool on in new[] { false, true }) { for (int k = 0; k < (taa ? 19 : i == 0 ? 3 : 1); k++) { if (taa) NewFrame(more, shot++); foreach (var g in poles) g.SetActive(front); SeamBlend.on = on; c.Render(); SeamBlend.on = was; foreach (var g in poles) g.SetActive(false); } Raw(dir + v.name + "_" + i + (on ? "_on" : "_off") + ".half", rt, TextureFormat.RGBAHalf); }
                var b = new CommandBuffer(); b.SetRenderTarget(one); b.ClearRenderTarget(true, true, Color.clear); b.SetGlobalMatrix("_SeamVP", vp); foreach (var r in seen) for (int k = 0; k < r.sharedMaterials.Length; k++) b.DrawRenderer(r, place, k, 0); Graphics.ExecuteCommandBuffer(b); b.Release(); Raw(dir + v.name + "_" + i + "_place.float", one, TextureFormat.RGBAFloat);
                info.AppendLine(v.name + " " + i + " " + string.Join(" ", Enumerable.Range(0, 16).Select(k => vp[k / 4, k % 4].ToString("R", System.Globalization.CultureInfo.InvariantCulture))));
            }
        }
        finally { foreach (var d in lent) { d.postProcessData = null; d.SetDirty(); } foreach (var g in poles) { Object.DestroyImmediate(g.GetComponent<Renderer>().sharedMaterial); Object.DestroyImmediate(g); } SeamBlend.on = was; ShaderUtil.allowAsyncCompilation = async; c.targetTexture = null; rt.Release(); one.Release(); Object.DestroyImmediate(c.gameObject); Object.DestroyImmediate(place); }
        File.WriteAllText(dir + "info.txt", w + " " + h + " " + steps + "\n" + info); return Path.GetFullPath(dir);
    }
}
