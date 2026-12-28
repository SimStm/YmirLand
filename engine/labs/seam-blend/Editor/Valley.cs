using System; using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering;
/// New textures and the blending of meshes, before the valley is built.
public static class Valley
{
    const string Dir = "Assets/ValleyLab/Textures/", Rocks = "Assets/SeamBlendLab/Rocks/"; public static readonly string[] Names = { "asphalt_porous", "asphalt_aged", "asphalt_cracked", "dirt_track", "mud_dry", "mud_wet", "meadow", "rock_face" }; static readonly float[] Size = { .7f, .9f, 3, 2, 2, 2, 2, 8 };
    static Texture2D Tex(string path, bool colour, bool normal) { var t = (TextureImporter)AssetImporter.GetAtPath(path); var k = normal ? TextureImporterType.NormalMap : TextureImporterType.Default; if (t.sRGBTexture != colour || t.textureType != k || t.anisoLevel != 8) { t.textureType = k; t.sRGBTexture = colour; t.anisoLevel = 8; t.SaveAndReimport(); } return AssetDatabase.LoadAssetAtPath<Texture2D>(path); }
    public static Material Ground(string n, float meters, int way = 1, float relief = 0)
    {
        var m = new Material(Shader.Find("ARB/Surface")); m.SetTexture("_BaseMap", Tex(Dir + n + "_Color.png", true, false)); m.SetTexture("_BumpMap", Tex(Dir + n + "_Normal.png", false, true)); m.SetTexture("_HeightMap", Tex(Dir + n + "_Height.png", false, false)); m.SetTexture("_MaskMap", Tex(Dir + n + "_Mask.png", false, false));
        float[] tint = { 1, .62f, .9f, .75f, .8f, .9f, .85f, 1 }; m.color = Color.white * tint[Array.IndexOf(Names, n)]; m.EnableKeyword("_MASKMAP"); m.SetFloat("_Smoothness", 1); m.mainTextureScale = Vector2.one * (meters / Size[Array.IndexOf(Names, n)]); if (way > 0) m.EnableKeyword(new[] { "", "_TILE_CELLS", "_TILE_BLEND", "_TILE_PIECES" }[way]); if (relief > 0) { m.EnableKeyword("_RELIEF"); m.SetFloat("_Relief", relief); } return m;
    }
    static GameObject Plane(Vector3 at, float meters, Material m) { var o = GameObject.CreatePrimitive(PrimitiveType.Plane); o.transform.position = at; o.transform.localScale = Vector3.one * meters / 10; o.GetComponent<Renderer>().sharedMaterial = m; return o; }
    public static void Textures()
    {
        Shots.Urp(); EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); Shots.Light(); Sun(-50); var o = Plane(Vector3.zero, 60, null); var r = o.GetComponent<Renderer>(); float[] relief = { 0, 0, 0, .015f, .03f, .04f, 0, 0 };
        for (int i = 0; i < Names.Length; i++) { bool wall = i == 7; o.transform.rotation = Quaternion.Euler(wall ? -90 : 0, 0, 0); o.transform.position = new Vector3(0, 0, wall ? 20 : 0); r.sharedMaterial = Ground(Names[i], 60, 2, relief[i]); Shots.Shot("tx_near_" + i, new Vector3(0, wall ? 2 : 1.2f, 0), new Vector3(0, wall ? 4 : 0, wall ? 20 : 2), 50, 960, 540); Shots.Shot("tx_far_" + i, new Vector3(0, 1.4f, -12), new Vector3(0, wall ? 6 : 0, wall ? 20 : 2), 60, 960, 540); }
    }
    static void Sun(float turn) => UnityEngine.Object.FindFirstObjectByType<Light>().transform.rotation = Quaternion.Euler(42, turn, 0);
    static GameObject Rock(string set, Vector3 at, float turn, float size, bool mark, float width = .3f)
    {
        var dir = Directory.GetDirectories(Rocks + set)[0].Replace('\\', '/') + "/files/"; var f = Directory.GetFiles(dir, "*.fbx")[0].Replace('\\', '/'); var o = UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(f)); string T(string k) => Directory.GetFiles(dir, "*_" + k + ".jpg")[0].Replace('\\', '/');
        var m = new Material(Shader.Find("Universal Render Pipeline/Lit")); m.SetTexture("_BaseMap", Tex(T("BaseColor"), true, false)); m.SetTexture("_BumpMap", Tex(T("Normal"), false, true)); m.SetTexture("_OcclusionMap", Tex(T("AO"), false, false)); m.EnableKeyword("_NORMALMAP"); m.EnableKeyword("_OCCLUSIONMAP"); m.SetFloat("_Smoothness", .2f);
        foreach (var r in o.GetComponentsInChildren<Renderer>()) r.sharedMaterials = Enumerable.Repeat(m, r.sharedMaterials.Length).ToArray(); o.transform.rotation = Quaternion.Euler(0, turn, 0) * o.transform.rotation; o.transform.localScale *= size; o.transform.position = at; var b = o.GetComponentsInChildren<Renderer>()[0].bounds;
        Debug.Log($"ARB_ {set} size {b.size} bottom {b.min.y - at.y:F2}"); if (mark) o.AddComponent<SeamBlend>().width = width; return o;
    }
    public static void Seams()
    {
        Shots.Urp(); EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); Shots.Light(); Sun(-35); Plane(Vector3.zero, 60, Ground("meadow", 60, 2)); var box = GameObject.CreatePrimitive(PrimitiveType.Cube); box.transform.position = new Vector3(6, .5f, 1); box.transform.localScale = new Vector3(8, 1.2f, 1); box.transform.rotation = Quaternion.Euler(0, 20, 0); box.GetComponent<Renderer>().sharedMaterial = Ground("rock_face", 8, 0); box.AddComponent<SeamBlend>().width = .3f;
        Rock("Granite", new Vector3(0, -.35f, 0), 20, 1, true); Rock("Mossy", new Vector3(-2.4f, -.3f, .6f), 70, 1, true); Rock("Basalt", new Vector3(1.9f, -.3f, .9f), 130, 1, true); Rock("Granite", new Vector3(-1.2f, -.3f, 1.4f), 200, .8f, true);
        foreach (int k in new[] { 0, 1, 2 }) { SeamBlend.on = k > 0; SeamBlend.show = Mathf.Max(0, k - 1); string t = new[] { "off", "on", "ids", "other", "copy" }[k]; Shots.Shot("sb_wide_" + t, new Vector3(-1, 1.7f, -5.5f), new Vector3(0, .5f, 0), 50, 1280, 720); Shots.Shot("sb_near_" + t, new Vector3(-1.3f, 1.2f, -2.4f), new Vector3(-1.2f, .1f, .2f), 50, 1280, 720); Shots.Shot("sb_far_" + t, new Vector3(-6, 3, -16), new Vector3(0, .5f, 0), 40, 1280, 720); }
        SeamBlend.on = true; SeamBlend.show = 0; foreach (var e in ShaderUtil.GetShaderMessages(Shader.Find("Hidden/SeamBlend"))) Debug.Log($"ARB_ {e.severity} {e.message} {e.file}:{e.line}"); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(), "Assets/SeamBlendLab/Seams.unity");
    }
    /// Milliseconds of the whole frame with and without the effect; the scene of Seams, seen from near and far.
    public static void SeamCost()
    {
        Shots.Urp(); EditorSceneManager.OpenScene("Assets/SeamBlendLab/Seams.unity"); var asset = (UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset)GraphicsSettings.defaultRenderPipeline; asset.supportsCameraDepthTexture = true; var cam = new GameObject("Eye").AddComponent<Camera>(); cam.fieldOfView = 50; var one = new Texture2D(1, 1, TextureFormat.RGB24, false);
        foreach (var size in new[] { new Vector2Int(1920, 1080), new Vector2Int(2560, 1440), new Vector2Int(3840, 2160) })
        {
            var rt = new RenderTexture(size.x, size.y, 24); rt.Create(); cam.targetTexture = rt; string line = size.x + ":";
            double T(int c) { var w = System.Diagnostics.Stopwatch.StartNew(); for (int i = 0; i < c; i++) cam.Render(); RenderTexture.active = rt; one.ReadPixels(new Rect(0, 0, 1, 1), 0, 0); RenderTexture.active = null; return w.Elapsed.TotalMilliseconds; }
            foreach (var (n, eye, at) in new[] { ("near", new Vector3(-1.3f, 1.2f, -2.4f), new Vector3(-1.2f, .1f, .2f)), ("wide", new Vector3(-1, 1.7f, -5.5f), new Vector3(0, .5f, 0)), ("far", new Vector3(-6, 3, -16), new Vector3(0, .5f, 0)) })
            {
                cam.transform.position = eye; cam.transform.rotation = Quaternion.LookRotation(at - eye); var ms = new double[2];
                for (int k = 0; k < 2; k++) { SeamBlend.on = k > 0; T(10); var t = new double[7]; for (int i = 0; i < 7; i++) t[i] = (T(45) - T(5)) / 40; Array.Sort(t); ms[k] = t[2]; } line += $"  {n} {ms[0]:F2} -> {ms[1]:F2}";
            }
            Debug.Log("ARB_ " + line);
        }
        asset.supportsCameraDepthTexture = false;
    }
}
