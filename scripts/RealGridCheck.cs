using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using YmirLand;
using YmirLand.Editor;

/// <summary>Real OSM area: imports terrain, modular buildings, road splines and AskrGarden trees, reopens the scene
/// and checks counts against city.json, ground contact and prefab links. Renders RealCity.png beside the project.</summary>
public static class RealGridCheck
{
#pragma warning disable 0649
    [Serializable] class Plant { public float height; public string id, leaf; }
    [Serializable] class Plants { public Plant[] instances; }
    [Serializable] class Item { public bool render, bridge, tunnel; public string id, @class, surface; public int segment; public float min_height, width; }
    [Serializable] class Map { public Plants vegetation; public Item[] buildings; public Item[] roads; }
#pragma warning restore 0649
    static void Check(bool ok,string label){ if(!ok) throw new Exception("Real city check failed: "+label); }

    static readonly System.Diagnostics.Stopwatch clock=new System.Diagnostics.Stopwatch();
    static string times="";
    static void Lap(string label){ times+=$" {label} {clock.Elapsed.TotalSeconds:0.0}s"; clock.Restart(); }

    public static void Run()
    {
        times=""; clock.Restart();
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        // Every run imports into new folders (over 1 GB for a dense area): drop the ones of earlier runs.
        foreach(var old in AssetDatabase.GetSubFolders(YmirLand.Editor.Places.Output))
            if(System.Text.RegularExpressions.Regex.IsMatch(old,@"\AAssets/SIMSDEV/YmirLand/(City|Roads|Terrain)( \d+)?\z")) AssetDatabase.DeleteAsset(old);
        string work=Path.GetFullPath(Path.Combine(Application.dataPath,"../.."));
        string folder=Path.Combine(work,"Fixture");
        string city=Path.Combine(folder,"city.json");
        var map=JsonUtility.FromJson<Map>(File.ReadAllText(city));
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        var grid=TerrainImporter.Import(Path.Combine(folder,"unity/terrain.json"));
        Lap("terrain");
        // Heights before the importer levels the ground under streets, to compare the pavement with the raw relief.
        var measured=Array.ConvertAll(grid.tiles,t=>t.terrainData.GetHeights(0,0,t.terrainData.heightmapResolution,t.terrainData.heightmapResolution));
        bool kits=Directory.Exists(Path.Combine(Application.dataPath,"SIMSDEV/YmirLand/Kit"));
        if(Environment.GetEnvironmentVariable("YMIR_STREETS")=="1")
        {   // Quick pass while tuning streets: no buildings, trees or saved scene.
            CityImporter.Import(city,grid,true);
            Debug.Log("YMIR_REAL_STREETS_ONLY "+Pavement(map,grid.GetComponentsInChildren<UnityEngine.Splines.SplineContainer>(),grid,measured));
            Moved(grid,measured);
            Render(grid,Path.Combine(work,"RealCity.png"));
            return;
        }
        CityImporter.PitchedRoofs=Environment.GetEnvironmentVariable("YMIR_PITCHED")=="1";
        CityImporter.Import(city,grid,false,(GameObject)null,kits);
        CityImporter.PitchedRoofs=false;
        Lap("buildings");
        CityImporter.Import(city,grid,true);
        Lap("roads");
        var oak=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/english_oak.fbx");
        var pine=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/scots_pine.fbx");
        // Conifers get the pine, every other class the oak (fallback).
        if(oak) CityImporter.Import(city,grid,false,new CityImporter.TreePalette{fallback=oak,needleleaved=pine});
        Lap("trees");
        Check(EditorSceneManager.SaveScene(grid.gameObject.scene,"Assets/RealCity.unity"),"save");
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        EditorSceneManager.OpenScene("Assets/RealCity.unity");
        grid=UnityEngine.Object.FindAnyObjectByType<TerrainGrid>();
        Check(grid && grid.tiles.Length==4,"terrains");
        Lap("save+open");
        var buildings=grid.transform.Find("YmirLand City");
        int layers=0;
        foreach(Transform t in grid.transform) if(t.name=="YmirLand City") layers++;
        Check(layers==1,"one building layer, found "+layers);
        int drawn=Array.FindAll(map.buildings,b=>b.render).Length;   // parents drawn by their building:part pieces stay hidden
        Check(buildings && buildings.childCount==drawn,"buildings "+(buildings?buildings.childCount:-1)+"/"+drawn);
        var roads=grid.GetComponentsInChildren<UnityEngine.Splines.SplineContainer>();
        int paved=Array.FindAll(map.roads,r=>!r.bridge && !r.tunnel).Length;   // bridges and tunnels are not draped
        Check(roads.Length>0 && roads.Length>=paved,"roads "+roads.Length+"/"+paved);
        foreach(var road in map.roads)
        {   // A trail is never drawn as asphalt unless the map says it is paved.
            bool trail=road.@class=="path" || road.@class=="track" || road.@class=="bridleway" || road.@class=="via_ferrata";
            if(!trail || road.bridge || road.tunnel || !(string.IsNullOrEmpty(road.surface) || road.surface=="rock")) continue;
            var ribbon=Array.Find(roads,r=>r.name==road.id+" #"+road.segment);
            Check(!ribbon || !ribbon.GetComponent<MeshRenderer>().sharedMaterial.name.StartsWith("road_asphalt"),"trail drawn as asphalt "+road.id);
        }
        foreach(var r in roads)
        {
            var road=Array.Find(map.roads,m=>r.name==m.id+" #"+m.segment);
            if(road!=null && road.@class=="footway" && string.IsNullOrEmpty(road.surface))
                Check(r.GetComponent<MeshRenderer>().sharedMaterial.name=="trim_concrete","concrete pavement "+r.name);
        }
        var looks=new System.Collections.Generic.SortedDictionary<string,int>();
        if(kits) foreach(Transform b in buildings) { string look=b.GetChild(0).name; looks[look]=looks.TryGetValue(look,out int c)?c+1:1; }
        Moved(grid,measured);
        int gables=0;
        foreach(var r in buildings.GetComponentsInChildren<MeshRenderer>()) if(r.name=="roof_gabled") gables++;
        Debug.Log("YMIR_REAL_GABLES "+gables);
        string slopes=Pavement(map,roads,grid,measured);
        int raised=0;
        var byName=new System.Collections.Generic.Dictionary<string,Transform>();   // ids contain "/", which Transform.Find reads as a path
        foreach(Transform t in buildings) byName[t.name]=t;
        foreach(var item in map.buildings)
        {   // No roof corner may be under the slope.
            if(!item.render || item.min_height>0) continue;
            byName.TryGetValue(item.id,out var building);
            Check(building,"building "+item.id);
            if(building.Find("Foundation")) raised++;
            var mesh=building.GetComponent<MeshFilter>().sharedMesh;
            foreach(var v in mesh.vertices)
            {
                if(v.y<mesh.bounds.max.y-.01f) continue;
                var p=building.TransformPoint(v);
                if(Physics.Raycast(p+Vector3.up*1000,Vector3.down,out var hit,3000))
                    Check(hit.point.y<p.y,"buried building "+item.id+" by "+(hit.point.y-p.y));
            }
        }
        int glazed=0, recessed=0;
        foreach(Transform building in buildings)
        {
            bool glass=false, inside=false, door=false;
            foreach(var r in building.GetComponentsInChildren<MeshRenderer>())
                foreach(var m in r.sharedMaterials)
                {
                    if(!m) continue;
                    if(m.name.StartsWith("window_glass"))
                    {
                        Check(m.renderQueue>=3000 && m.color.a<.5f,"transparent glass");
                        glass=true;
                    }
                    if(m.name.StartsWith("window_interior")) inside=true;
                    if(m.name.StartsWith("door_wood")) door=true;
                }
            if(glass) { // Walled in by neighbours, a building may keep only its door, whose pane has no recess.
                Check(inside || door,"recess behind glass "+building.name); glazed++; if(inside) recessed++; }
        }
        Check(!kits || recessed>glazed*.9f,"window recesses "+recessed+"/"+glazed);
        if(kits) Debug.Log("YMIR_REAL_LEVELS "+Levels(buildings));
        int trees=0, pines=0;
        if(oak && map.vegetation.instances.Length==0)
            Check(!grid.transform.Find("YmirLand Vegetation"),"no vegetation group without tree points");
        else if(oak)
        {
            var group=grid.transform.Find("YmirLand Vegetation");
            Check(group && group.childCount==map.vegetation.instances.Length,"trees "+(group?group.childCount:-1));
            var plants=new System.Collections.Generic.Dictionary<string,Plant>();
            foreach(var p in map.vegetation.instances) plants[p.id]=p;
            foreach(Transform tree in group)
            {
                Check(PrefabUtility.IsPartOfPrefabInstance(tree),"prefab link");
                plants.TryGetValue(tree.name.Split(' ')[0],out var plant);
                Check(plant!=null,"tree id "+tree.name);
                var source=PrefabUtility.GetCorrespondingObjectFromOriginalSource(tree.gameObject);
                var expected=plant.leaf=="needleleaved" && pine ? pine : oak;
                Check(source==expected,"tree model "+tree.name+" "+(source?source.name:"none"));
                if(source==pine) pines++;
                var lods=tree.GetComponentInChildren<LODGroup>();   // the first LOD is the tree
                var rs=lods?lods.GetLODs()[0].renderers:tree.GetComponentsInChildren<Renderer>();
                var b=rs[0].bounds; foreach(var r in rs) b.Encapsulate(r.bounds);
                Check(Physics.Raycast(tree.position+Vector3.up*500,Vector3.down,out var hit,1000)
                      && Mathf.Abs(b.min.y-hit.point.y)<.05f,"tree ground "+tree.name);
                trees++;
            }
        }
        Lap("checks");
        Render(grid,Path.Combine(work,"RealCity.png"));
        Lap("render");
        Debug.Log("YMIR_REAL_TIMES"+times);
        Debug.Log($"YMIR_REAL_PASS {buildings.childCount} buildings, {roads.Length} road splines, {trees} trees ({pines} pines), {glazed} glazed buildings, {raised} on foundations on 4 terrains after reload; {slopes}; {string.Join(", ",System.Linq.Enumerable.Select(looks,l=>l.Key+" "+l.Value))}");
    }

    /// Every modular building has a detailed level and a distant one, which draws less and keeps its windows.
    static string Levels(Transform buildings)
    {
        long near=0, far=0; int nearDraws=0, farDraws=0, plain=0;
        foreach(Transform b in buildings)
        {
            var group=b.GetComponent<LODGroup>();
            if(!group)
            {   // Walled in on every side: no facade was built, so there is nothing to leave out.
                foreach(var f in b.GetComponentsInChildren<MeshFilter>()) Check(!f.sharedMesh.name.StartsWith("Facade_"),"two levels "+b.name);
                plain++; continue;
            }
            Check(group.lodCount==2,"two levels "+b.name);
            var lods=group.GetLODs();
            Check(lods[1].renderers.Length>0 && lods[1].renderers.Length<lods[0].renderers.Length,"lighter distant level "+b.name);
            Check(lods[0].screenRelativeTransitionHeight>0 && lods[1].screenRelativeTransitionHeight==0,"never culled "+b.name);
            var wall=b.GetComponent<MeshRenderer>().sharedMaterials[0];
            Check(wall.name.StartsWith("distant_") && wall.mainTexture && AssetDatabase.Contains(wall.mainTexture),"distant windows "+b.name);
            for(int k=0;k<2;k++) foreach(var r in lods[k].renderers)
            {
                var mesh=r.GetComponent<MeshFilter>().sharedMesh; long triangles=0;
                for(int s=0;s<mesh.subMeshCount;s++) triangles+=mesh.GetIndexCount(s)/3;
                if(k==0) { near+=triangles; nearDraws+=mesh.subMeshCount; } else { far+=triangles; farDraws+=mesh.subMeshCount; }
            }
        }
        Check(plain<buildings.childCount*.02f,"buildings without a facade "+plain);
        return $"{plain} without a facade; near {near} triangles in {nearDraws} meshes, far {far} in {farDraws}";
    }

    static Vector3 worstJoint, worstMove; static string worstName;

    static void Moved(TerrainGrid grid,float[][,] measured)
    {
        var moved=new System.Collections.Generic.List<float>();   // metres the levelling cut or filled, where it did
        float most=0; var place=Vector3.zero;
        for(int t=0;t<grid.tiles.Length;t++)
        {
            var data=grid.tiles[t].terrainData; int n=data.heightmapResolution;
            var now=data.GetHeights(0,0,n,n);
            for(int j=0;j<n;j++) for(int i=0;i<n;i++) { float d=Mathf.Abs(now[j,i]-measured[t][j,i])*data.size.y; if(d>.02f) moved.Add(d); if(d>most) { most=d; worstMove=grid.tiles[t].transform.position+new Vector3(i*data.size.x/(n-1),now[j,i]*data.size.y,j*data.size.z/(n-1)); place=grid.transform.InverseTransformPoint(worstMove); place.y=(now[j,i]-measured[t][j,i])*data.size.y; } }
        }
        moved.Sort();
        if(moved.Count>0) Debug.Log($"YMIR_REAL_MOVED {moved.Count/(float)(measured[0].Length*4):P1} of the terrain, p50/p95/max {moved[moved.Count/2]:F2}/{moved[(int)(moved.Count*.95f)]:F2}/{moved[moved.Count-1]:F2} m, most (east, change, north) {place:F1}");
    }

    /// Tilt across the street and height wobble along it (distance to the straight line 5 m each side), before and after.
    static string Pavement(Map map,UnityEngine.Splines.SplineContainer[] roads,TerrainGrid grid,float[][,] measured)
    {
        float side=grid.At(0,0).terrainData.size.x;
        float Raw(Vector3 p)
        {
            int x=Mathf.Clamp((int)(p.x/side),0,grid.columns-1), z=Mathf.Clamp((int)(p.z/side),0,grid.rows-1);
            int index=(grid.rows-1-z)*grid.columns+x;
            var h=measured[index]; int n=h.GetLength(0)-1;
            float u=Mathf.Clamp((p.x/side-x)*n,0,n-.001f), v=Mathf.Clamp((p.z/side-z)*n,0,n-.001f);
            int i=(int)u, j=(int)v; u-=i; v-=j;
            return Mathf.Lerp(Mathf.Lerp(h[j,i],h[j,i+1],u),Mathf.Lerp(h[j+1,i],h[j+1,i+1],u),v)*grid.tiles[index].terrainData.size.y;
        }
        var kinds=new System.Collections.Generic.HashSet<string>{"primary","secondary","tertiary","residential","unclassified","service"};
        var tilt=new[]{new System.Collections.Generic.List<float>(),new System.Collections.Generic.List<float>()};
        var wobble=new[]{new System.Collections.Generic.List<float>(),new System.Collections.Generic.List<float>()};
        var named=new System.Collections.Generic.Dictionary<string,UnityEngine.Splines.SplineContainer>();
        foreach(var r in roads) named[r.name]=r;
        // Centre points of every street in 10 m cells: a sample close to another street is at a junction or a joint.
        var cells=new System.Collections.Generic.Dictionary<Vector2Int,System.Collections.Generic.List<(Vector3 p,string name)>>();
        Vector2Int Cell(Vector3 p)=>new Vector2Int(Mathf.FloorToInt(p.x/10),Mathf.FloorToInt(p.z/10));
        foreach(var road in map.roads)
        {
            if(!kinds.Contains(road.@class) || !named.TryGetValue(road.id+" #"+road.segment,out var ribbon)) continue;
            var v=ribbon.GetComponent<MeshFilter>().sharedMesh.vertices;
            int row=Mathf.CeilToInt(road.width/.75f)+1;
            for(int i=row/2;i<v.Length;i+=row*4)
            {
                var c=Cell(v[i]);
                if(!cells.TryGetValue(c,out var list)) cells[c]=list=new System.Collections.Generic.List<(Vector3,string)>();
                list.Add((v[i],ribbon.name));
            }
        }
        bool Joint(Vector3 p,string name)
        {
            var c=Cell(p);
            for(int x=-1;x<=1;x++) for(int z=-1;z<=1;z++)
                if(cells.TryGetValue(c+new Vector2Int(x,z),out var list))
                    foreach(var o in list) if(o.name!=name && new Vector2(o.p.x-p.x,o.p.z-p.z).sqrMagnitude<100) return true;
            return false;
        }
        var joint=new[]{new System.Collections.Generic.List<float>(),new System.Collections.Generic.List<float>()};
        float worst=0;
        foreach(var road in map.roads)
        {
            if(!kinds.Contains(road.@class) || !named.TryGetValue(road.id+" #"+road.segment,out var ribbon)) continue;
            var v=ribbon.GetComponent<MeshFilter>().sharedMesh.vertices;
            int row=Mathf.CeilToInt(road.width/.75f)+1, count=v.Length/row, reach=7;
            for(int i=0;i<count;i+=4)
            {
                Vector3 a=v[i*row], b=v[i*row+row-1];
                float across=new Vector2(a.x-b.x,a.z-b.z).magnitude;
                if(across<.5f) continue;
                tilt[0].Add(Mathf.Abs(Raw(a)-Raw(b))/across); tilt[1].Add(Mathf.Abs(a.y-b.y)/across);
                if(i<reach || i+reach>=count) continue;
                Vector3 p=v[(i-reach)*row+row/2], q=v[i*row+row/2], s=v[(i+reach)*row+row/2];
                wobble[0].Add(Mathf.Abs(Raw(q)-(Raw(p)+Raw(s))/2)); wobble[1].Add(Mathf.Abs(q.y-(p.y+s.y)/2));
                if(!Joint(q,ribbon.name)) continue;
                joint[0].Add(wobble[0][wobble[0].Count-1]); joint[1].Add(wobble[1][wobble[1].Count-1]);
                if(joint[1][joint[1].Count-1]>worst) { worst=joint[1][joint[1].Count-1]; worstJoint=ribbon.transform.TransformPoint(q); worstName=ribbon.name; }
            }
        }
        if(wobble[0].Count==0) return "no streets";
        float P(System.Collections.Generic.List<float> list,float share) { list.Sort(); return list[(int)((list.Count-1)*share)]; }
        string text=$"tilt across p50/p95 {P(tilt[0],.5f):P1}/{P(tilt[0],.95f):P1} -> {P(tilt[1],.5f):P1}/{P(tilt[1],.95f):P1}, wobble p50/p95 {P(wobble[0],.5f):F3}/{P(wobble[0],.95f):F3} -> {P(wobble[1],.5f):F3}/{P(wobble[1],.95f):F3} m";
        if(joint[0].Count>0) text+=$", at joints p95/p99/max {P(joint[0],.95f):F3}/{P(joint[0],.99f):F3}/{P(joint[0],1):F3} -> {P(joint[1],.95f):F3}/{P(joint[1],.99f):F3}/{P(joint[1],1):F3} m, worst {worstName} {worstJoint:F1}";
        Debug.Log("YMIR_REAL_STREETS "+text);
        Check(!CityImporter.LevelRoads || P(tilt[1],.5f)<=Mathf.Max(.01f,P(tilt[0],.5f)*.5f),"streets levelled: "+text);
        return text;
    }

    /// The overview with every facade against the distant level: colour difference and time per frame, in turns so that
    /// other programs slow both alike. And the same tower just beyond the switch, in both levels.
    static void Compare(TerrainGrid grid,Camera cam,Texture2D img,string path)
    {
        var city=grid.transform.Find("YmirLand City");
        var groups=city?city.GetComponentsInChildren<LODGroup>():new LODGroup[0];
        if(groups.Length==0) return;
        string folder=Path.GetDirectoryName(path);
        Color32[] Shot(int level,string file)
        {
            foreach(var g in groups) g.ForceLOD(level);
            cam.Render(); RenderTexture.active=cam.targetTexture; img.ReadPixels(new Rect(0,0,img.width,img.height),0,0); img.Apply();
            if(file!=null) File.WriteAllBytes(Path.Combine(folder,file),img.EncodeToPNG());
            return img.GetPixels32();
        }
        string Difference(Color32[] a,Color32[] b)
        {
            double sum=0, sa=0, sb=0;
            for(int i=0;i<a.Length;i++)
            {
                sum+=Mathf.Abs(a[i].r-b[i].r)+Mathf.Abs(a[i].g-b[i].g)+Mathf.Abs(a[i].b-b[i].b);
                sa+=a[i].r+a[i].g+a[i].b; sb+=b[i].r+b[i].g+b[i].b;
            }
            return $"difference {sum/a.Length/3:0.0}/255, mean {sa/a.Length/3:0.0} -> {sb/a.Length/3:0.0}";
        }
        string text="overview "+Difference(Shot(0,"RealFar0.png"),Shot(1,"RealFar1.png"));
        var spent=new[]{new System.Collections.Generic.List<double>(),new System.Collections.Generic.List<double>()};
        for(int turn=0;turn<7;turn++) for(int level=0;level<2;level++)
        {
            foreach(var g in groups) g.ForceLOD(level);
            cam.Render(); RenderTexture.active=cam.targetTexture; img.ReadPixels(new Rect(0,0,1,1),0,0);   // settle, wait for the GPU
            var watch=System.Diagnostics.Stopwatch.StartNew();
            cam.Render(); RenderTexture.active=cam.targetTexture; img.ReadPixels(new Rect(0,0,1,1),0,0);
            spent[level].Add(watch.Elapsed.TotalMilliseconds);
        }
        foreach(var list in spent) list.Sort();
        text+=$"; frame median {spent[0][3]:0} -> {spent[1][3]:0} ms";
        // The tallest building, seen from 160 m and a little above its middle.
        LODGroup tower=groups[0];
        foreach(var g in groups) if(g.size>tower.size && g.size<90) tower=g;
        var place=cam.transform.position; var turned=cam.transform.rotation;
        var middle=tower.transform.TransformPoint(tower.localReferencePoint);
        cam.transform.position=middle+new Vector3(.6f,.35f,-.8f).normalized*(160+tower.size/2); cam.transform.LookAt(middle);
        text+="; tower "+Difference(Shot(0,"RealTower0.png"),Shot(1,"RealTower1.png"));
        cam.transform.SetPositionAndRotation(place,turned);
        foreach(var g in groups) g.ForceLOD(-1);
        Debug.Log("YMIR_REAL_COMPARE "+text);
    }

    static void Render(TerrainGrid grid,string path)
    {
        if(SystemInfo.graphicsDeviceType==UnityEngine.Rendering.GraphicsDeviceType.Null) return;
        float size=grid.At(0,0).terrainData.size.x*2;
        var center=grid.At(0,0).transform.position+new Vector3(size/2,0,0);
        center.z=grid.At(0,0).transform.position.z+grid.At(0,0).terrainData.size.z-size/2;
        Physics.Raycast(center+Vector3.up*2000,Vector3.down,out var ground,4000);
        center.y=ground.point.y;
        var sun=new GameObject("Sun").AddComponent<Light>();
        sun.type=LightType.Directional; sun.shadows=LightShadows.Soft;
        sun.transform.rotation=Quaternion.Euler(40,135,0); sun.color=new Color(1f,.94f,.84f); sun.intensity=1.3f;
        RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=new Color(.55f,.62f,.7f);
        RenderSettings.ambientEquatorColor=new Color(.4f,.45f,.5f);
        RenderSettings.ambientGroundColor=new Color(.27f,.3f,.33f);
        QualitySettings.shadowDistance=size*2;
        var cam=new GameObject("Camera").AddComponent<Camera>();
        cam.fieldOfView=38; cam.nearClipPlane=1; cam.farClipPlane=size*6;
        cam.clearFlags=CameraClearFlags.SolidColor; cam.backgroundColor=new Color(.62f,.74f,.86f);
        cam.transform.position=center+new Vector3(size*.55f,size*.45f,-size*.75f);
        // Steep areas (an Alpine valley side) rise above a camera set from the centre: keep it over the highest ground,
        // or it looks at the terrain from below and only the trees show.
        float top=grid.At(0,0).transform.position.y+grid.At(0,0).terrainData.size.y;
        if(cam.transform.position.y<top+size*.2f) cam.transform.position=new Vector3(cam.transform.position.x,top+size*.2f,cam.transform.position.z);
        cam.transform.LookAt(center);
        var rt=new RenderTexture(1600,1000,24); cam.targetTexture=rt; cam.Render();
        RenderTexture.active=rt;
        var img=new Texture2D(1600,1000,TextureFormat.RGB24,false);
        img.ReadPixels(new Rect(0,0,1600,1000),0,0); img.Apply();
        File.WriteAllBytes(path,img.EncodeToPNG());
        Compare(grid,cam,img,path);
        // Top view of a 500 m window around the centre: the shape of the streets.
        cam.orthographic=true; cam.orthographicSize=250*1000/1600f;
        cam.transform.position=center+Vector3.up*1500; cam.transform.rotation=Quaternion.Euler(90,0,0);
        cam.farClipPlane=4000; cam.Render();
        RenderTexture.active=rt; img.ReadPixels(new Rect(0,0,1600,1000),0,0); img.Apply();
        File.WriteAllBytes(Path.Combine(Path.GetDirectoryName(path),"RealStreets.png"),img.EncodeToPNG());
        if(worstName!=null)
        {   // The roughest street joint, from 35 m, without the buildings that may hide it.
            var hidden=grid.transform.Find("YmirLand City");
            if(hidden) hidden.gameObject.SetActive(false);
            cam.orthographic=false; cam.nearClipPlane=.3f;
            cam.transform.position=worstJoint+new Vector3(20,22,-20); cam.transform.LookAt(worstJoint);
            cam.Render(); RenderTexture.active=rt; img.ReadPixels(new Rect(0,0,1600,1000),0,0); img.Apply();
            File.WriteAllBytes(Path.Combine(Path.GetDirectoryName(path),"RealJoint.png"),img.EncodeToPNG());
            if(hidden) hidden.gameObject.SetActive(true);
            // And the place where levelling moved the ground most.
            cam.transform.position=worstMove+new Vector3(30,35,-30); cam.transform.LookAt(worstMove);
            cam.Render(); RenderTexture.active=rt; img.ReadPixels(new Rect(0,0,1600,1000),0,0); img.Apply();
            File.WriteAllBytes(Path.Combine(Path.GetDirectoryName(path),"RealCut.png"),img.EncodeToPNG());
        }
        // Close view of the building with the deepest foundation: how it meets the slope.
        Bounds deepest=default;
        foreach(var r in grid.GetComponentsInChildren<MeshRenderer>())
            if(r.name=="Foundation" && r.bounds.size.y>deepest.size.y) deepest=r.bounds;
        if(deepest.size.y>0)
        {
            cam.orthographic=false; cam.nearClipPlane=.3f;
            float best=float.NegativeInfinity; var spot=deepest.center;
            for(int i=0;i<16;i++)
            {   // From the downhill side, where the foundation shows.
                var d=Quaternion.Euler(0,i*22.5f,0)*Vector3.forward*(40+deepest.extents.magnitude*2);
                var eye=new Vector3(deepest.center.x+d.x,deepest.max.y+15,deepest.center.z+d.z);
                if(!Physics.Raycast(eye+Vector3.up*1000,Vector3.down,out var below,4000)) continue;
                if(eye.y-below.point.y>best) { best=eye.y-below.point.y; spot=eye; }
            }
            cam.transform.position=spot; cam.transform.LookAt(deepest.center+Vector3.up*deepest.extents.y);
            cam.Render(); RenderTexture.active=rt; img.ReadPixels(new Rect(0,0,1600,1000),0,0); img.Apply();
            File.WriteAllBytes(Path.Combine(Path.GetDirectoryName(path),"RealSlope.png"),img.EncodeToPNG());
        }
        RenderTexture.active=null; cam.targetTexture=null; rt.Release();
    }
}
