using System; using System.Linq; using UnityEditor; using UnityEngine;
/// Milliseconds that the effect adds to a frame: the same frame with and without it, in turns, so that other work on the computer weighs on both.
/// The rounds must not be short: in five frames the graphics card does not reach its full speed, and all looks three times as dear.
/// Every frame also carries the same heavy copies, so the graphics card is always the one that is late and the difference is its time. The time of the processor is apart, after the slash.
public static class SeamPrice
{
    public static Action<int> prepare; // Called with the number of the test before each round.
    public static string Run(int w = 2560, int h = 1440, int rounds = 16, int frames = 30, string only = null, params Vector4[] tests)
    {
        bool was = SeamBlend.on, async = ShaderUtil.allowAsyncCompilation; ShaderUtil.allowAsyncCompilation = false; var c = new GameObject("Eye") { hideFlags = HideFlags.HideAndDontSave }.AddComponent<Camera>(); c.nearClipPlane = .05f; c.farClipPlane = 200; var rt = new RenderTexture(w, h, 24); c.targetTexture = rt; var one = new Texture2D(1, 1, TextureFormat.RGB24, false); var line = new System.Text.StringBuilder(w + "x" + h + ":");
        var big = new RenderTexture(3840, 2160, 0, RenderTextureFormat.ARGBHalf); var big2 = new RenderTexture(3840, 2160, 0, RenderTextureFormat.ARGBHalf); double cpu = 0;
        double T(int n) { var s = System.Diagnostics.Stopwatch.StartNew(); cpu = 0; for (int i = 0; i < n; i++) { for (int k = 0; k < 6; k++) { Graphics.Blit(big, big2); Graphics.Blit(big2, big); } double t0 = s.Elapsed.TotalMilliseconds; c.Render(); cpu += s.Elapsed.TotalMilliseconds - t0; } RenderTexture.active = rt; one.ReadPixels(new Rect(0, 0, 1, 1), 0, 0); RenderTexture.active = null; return s.Elapsed.TotalMilliseconds; }
        if (tests.Length == 0) tests = new[] { Vector4.zero }; int all = tests.Length + 1; void Set(int k) { prepare?.Invoke(k); SeamBlend.on = k > 0; Shader.SetGlobalVector("_SeamTest", k > 0 ? tests[k - 1] : Vector4.zero); } // Parts of the shader can be switched off one by one while it is worked on.
        try
        {
            foreach (var (n, eye, at, fov) in new[] { ("against the camera", new Vector3(-1.3f, 1.2f, -2.4f), new Vector3(-1.2f, .1f, .2f), 50f), ("normal", new Vector3(-1, 1.7f, -5.5f), new Vector3(0, .5f, 0), 50f), ("far", new Vector3(-6, 3, -16), new Vector3(0, .5f, 0), 50f), ("owner", new Vector3(-1.31f, 1.33f, -1.43f), new Vector3(-1.2f, .4f, -.45f), 60f) })
            {
                if (only != null && n != only) continue; c.fieldOfView = fov; c.transform.position = eye; c.transform.rotation = Quaternion.LookRotation(at - eye); var ms = new double[all][]; var pr = new double[all][]; for (int k = 0; k < all; k++) { ms[k] = new double[rounds]; pr[k] = new double[rounds]; } double Q(double[] a) { Array.Sort(a); return a[a.Length / 4]; }
                for (int k = 0; k < all; k++) { Set(k); T(4); } for (int i = 0; i < rounds; i++) for (int k = 0; k < all; k++) { Set(k); T(4); ms[k][i] = T(frames) / frames; pr[k][i] = cpu / frames; }
                line.Append($"  {n} (frame {Q(ms[0]):F1})"); for (int k = 1; k < all; k++) line.Append($" {Q(ms[k]) - Q(ms[0]):F2} / {Q(pr[k]) - Q(pr[0]):F2}" + (k < all - 1 ? "," : ""));
            }
        }
        finally { Set(0); SeamBlend.on = was; ShaderUtil.allowAsyncCompilation = async; c.targetTexture = null; rt.Release(); big.Release(); big2.Release(); UnityEngine.Object.DestroyImmediate(c.gameObject); UnityEngine.Object.DestroyImmediate(one); }
        return line.ToString();
    }
}
