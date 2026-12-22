using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using YmirLand;
using YmirLand.Editor;

public static class UnityGridCheck
{
    static void Check(bool ok, string message)
    {
        if (!ok) throw new Exception(message);
    }

    public static void Run()
    {
        var folder = Path.GetFullPath(Path.Combine(Application.dataPath, "../../Fixture/unity"));
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        var grid = TerrainImporter.Import(Path.Combine(folder, "terrain.json"));
        Verify(grid, folder);
        const string scene = "Assets/Grid.unity";
        Check(EditorSceneManager.SaveScene(grid.gameObject.scene, scene), "Save failed");
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        EditorSceneManager.OpenScene(scene);
        Verify(UnityEngine.Object.FindAnyObjectByType<TerrainGrid>(), folder);
        if (SystemInfo.graphicsDeviceType != UnityEngine.Rendering.GraphicsDeviceType.Null)
            Render(Path.GetFullPath(Path.Combine(Application.dataPath, "../../Grid.png")));
        Debug.Log("YMIR_GRID_PASS: 16 terrains, shared borders, orientation, texture, colliders, neighbors and scene reload");
    }

    static void Render(string path)
    {
        var sun = new GameObject("Sun").AddComponent<Light>();
        sun.type = LightType.Directional;
        sun.transform.rotation = Quaternion.Euler(38, 135, 0);
        sun.intensity = 1.15f;
        RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
        RenderSettings.ambientLight = new Color(.43f, .5f, .59f);
        var cam = new GameObject("Camera").AddComponent<Camera>();
        cam.orthographic = true;
        cam.orthographicSize = 1380;
        cam.nearClipPlane = 1;
        cam.farClipPlane = 9000;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(.06f,.095f,.14f);
        cam.transform.position = new Vector3(3100, 2600, -3900);
        cam.transform.LookAt(new Vector3(1000, 390, -1000));
        var target = new RenderTexture(1600,1000,24);
        cam.targetTexture = target;
        cam.Render();
        RenderTexture.active = target;
        var image = new Texture2D(1600,1000,TextureFormat.RGB24,false);
        image.ReadPixels(new Rect(0,0,1600,1000),0,0);
        image.Apply();
        File.WriteAllBytes(path, image.EncodeToPNG());
        // Temporary exploded view for visual inspection. The saved scene stays connected.
        TerrainGrid grid = UnityEngine.Object.FindAnyObjectByType<TerrainGrid>();
        for (int y = 0; y < grid.rows; y++)
        for (int x = 0; x < grid.columns; x++)
        {
            Terrain tile = grid.At(x,y);
            tile.SetNeighbors(null, null, null, null);
            tile.transform.position += new Vector3((x-1.5f)*120,0,(1.5f-y)*120);
            tile.Flush();
        }
        cam.Render();
        RenderTexture.active = target;
        image.ReadPixels(new Rect(0,0,1600,1000),0,0);
        image.Apply();
        File.WriteAllBytes(Path.Combine(Path.GetDirectoryName(path), "Split.png"), image.EncodeToPNG());
        RenderTexture.active = null;
        cam.targetTexture = null;
        target.Release();
        UnityEngine.Object.DestroyImmediate(target);
        UnityEngine.Object.DestroyImmediate(image);
    }

    static void Verify(TerrainGrid grid, string folder)
    {
        int expected = File.ReadAllBytes(Path.Combine(folder,"tiles","0_0.r16")).Length == 1025*1025*2 ? 1025 : 129;
        Debug.Log($"YmirLand grid: {4*(expected-1)+1} samples per side");
        Check(grid && grid.tiles.Length == 16, "Tile count");
        for (int y = 0; y < 4; y++)
        for (int x = 0; x < 4; x++)
        {
            var tile = grid.At(x,y);
            TerrainData d = tile.terrainData;
            int n = d.heightmapResolution;
            Check(n == expected && d.size.x == 500 && d.size.z == 500, "Dimensions");
            var p = tile.transform.position;
            Check(p.x == x*500 && p.z == -(y+1)*500, "Position");
            Check(tile.GetComponent<TerrainCollider>().terrainData == d, "Collider");
            Check(tile.leftNeighbor == grid.At(x-1,y) && tile.rightNeighbor == grid.At(x+1,y)
                && tile.topNeighbor == grid.At(x,y-1) && tile.bottomNeighbor == grid.At(x,y+1), "Neighbors");
            var heights = d.GetHeights(0,0,n,n);
            var raw = File.ReadAllBytes(Path.Combine(folder,"tiles",$"{x}_{y}.r16"));
            var color = d.terrainLayers[0].diffuseTexture;
            Check(d.alphamapTextures.Length == 1 && AssetDatabase.Contains(d.alphamapTextures[0]), "Persisted weights");
            Check(color && color.width == n && d.GetAlphamaps(0,0,1,1)[0,0,0] > .99f, "Texture");
            for (int i = 0; i < n; i++)
            {
                int k = i * 2;
                Check(Mathf.Abs(heights[n-1,i]-(raw[k]+raw[k+1]*256)/65535f)<.00005f,"North orientation");
                if (x>0)
                {
                    var left=tile.leftNeighbor.terrainData;
                    Check(left.GetHeight(n-1,i)==d.GetHeight(0,i),"East seam");
                    Check(left.terrainLayers[0].diffuseTexture.GetPixel(n-1,i)==color.GetPixel(0,i),"East color");
                }
                if (y>0)
                {
                    var top=tile.topNeighbor.terrainData;
                    Check(top.GetHeight(i,0)==d.GetHeight(i,n-1),"South seam");
                    Check(top.terrainLayers[0].diffuseTexture.GetPixel(i,0)==color.GetPixel(i,n-1),"South color");
                }
            }
        }
    }
}
