using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using YmirLand;
using YmirLand.Editor;

public static class CityGridCheck
{
#pragma warning disable 0649
    [Serializable] class Footprint { public float[] xz; }
    [Serializable] class Address { public string id,entrance_road; public int entrance_edge; public Footprint[] rings; }
    [Serializable] class Plant { public float height; public string id; }
    [Serializable] class Plants { public Plant[] instances; }
    [Serializable] class Map { public Plants vegetation; public Address[] buildings; }
#pragma warning restore 0649
    static void Check(bool ok,string label)
    {
        if (!ok) throw new Exception("City check failed: "+label);
    }

    public static void Run()
    {
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        // Every run imports into new folders (over 1 GB for a dense area): drop the ones of earlier runs.
        foreach(var old in AssetDatabase.GetSubFolders("Assets"))
            if(System.Text.RegularExpressions.Regex.IsMatch(old,@"\AAssets/YmirLand (City|Terrain)( \d+)?\z")) AssetDatabase.DeleteAsset(old);
        string work=Path.GetFullPath(Path.Combine(Application.dataPath,"../.."));
        string folder=Path.Combine(work,"Fixture");
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        var grid=TerrainImporter.Import(Path.Combine(folder,"unity/terrain.json"));
        string city=Path.Combine(folder,"city.json");
        var frame=grid.frameId;
        grid.frameId="wrong";
        bool rejected=false;
        try { CityImporter.Import(city,grid); } catch (InvalidDataException) { rejected=true; }
        Check(rejected,"frame");
        grid.frameId=frame;
        bool kits=Directory.Exists(Path.Combine(Application.dataPath,"YmirLandKit"));
        CityImporter.LitWindows=.35f;
        var root=CityImporter.Import(city,grid,false,(GameObject)null,kits);
        CityImporter.LitWindows=0;
        Check(root.transform.childCount==45,"building count");
        CityImporter.Import(city,grid,true);
        var oak=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/english_oak.fbx");
        if(oak) CityImporter.Import(city,grid,false,oak);
        Check(EditorSceneManager.SaveScene(root.scene,"Assets/City.unity"),"save");
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        EditorSceneManager.OpenScene("Assets/City.unity");
        grid=UnityEngine.Object.FindAnyObjectByType<TerrainGrid>();
        foreach(var t in grid.tiles) Check(t.heightmapPixelError<=1,"road terrain precision");
        if(oak)
        {
            var trees=grid.transform.Find("YmirLand Vegetation");
            var plants=JsonUtility.FromJson<Map>(File.ReadAllText(city)).vegetation.instances;
            Check(trees && trees.childCount==plants.Length && plants.Length>20,"trees");
            int index=0;
            foreach(Transform tree in trees)
            {
                Check(PrefabUtility.IsPartOfPrefabInstance(tree),"prefab link");
                var lods=tree.GetComponentInChildren<LODGroup>();   // the first LOD is the tree
                var renderers=lods?lods.GetLODs()[0].renderers:tree.GetComponentsInChildren<Renderer>();
                var bounds=renderers[0].bounds;
                foreach(var r in renderers) bounds.Encapsulate(r.bounds);
                Check(Mathf.Abs(bounds.size.y-plants[index++].height)<.01f,"tree height");
                Check(Physics.Raycast(tree.position+Vector3.up*100,Vector3.down,out var ground,200)
                    && Mathf.Abs(bounds.min.y-ground.point.y)<.02f,"tree ground");
            }
            Debug.Log("YMIR_CITY_TREES_PASS "+index+" linked oaks, height and ground after reload");
        }
        var roads=grid.GetComponentsInChildren<UnityEngine.Splines.SplineContainer>();
        Check(roads.Length==6,"road count");
        var surfaces=new System.Collections.Generic.HashSet<string>();
        foreach(var road in roads)
        {
            var spline=road.Spline;
            float length=0;
            for(int i=1;i<spline.Count;i++)
            {
                Vector3 d=spline[i].Position-spline[i-1].Position;
                length+=new Vector2(d.x,d.z).magnitude;
            }
            Vector3 span=spline[spline.Count-1].Position-spline[0].Position;
            float expected=Mathf.Abs(span.x)>Mathf.Abs(span.z)?439.49f:430.14f;
            Check(Mathf.Abs(length-expected)<expected*.01f,"length "+length);
            var mesh=road.GetComponent<MeshFilter>().sharedMesh;
            Check(AssetDatabase.Contains(mesh),"road persistence");
            Check(mesh.uv.Length==mesh.vertexCount && Mathf.Abs(mesh.uv[mesh.vertexCount-1].y*4-length)<.01f,"metric UV");
            if(File.Exists(Path.Combine(folder,"textures/road_asphalt_new/albedo.png")))
            {
                var mat=road.GetComponent<MeshRenderer>().sharedMaterial;
                surfaces.Add(mat.name);
                Check(mesh.tangents.Length==mesh.vertexCount,"road tangents");
                foreach(var slot in new[]{"_BumpMap","_OcclusionMap","_MetallicGlossMap"})
                    Check(mat.GetTexture(slot) && AssetDatabase.Contains(mat.GetTexture(slot)),slot);
                var tex=mat.mainTexture;
                Check(tex && tex.width==2048 && AssetDatabase.Contains(tex),"asphalt reload");
            }
            foreach(var vertex in mesh.vertices)
            {
                var world=road.transform.TransformPoint(vertex);
                Check(Physics.Raycast(world+Vector3.up*100,Vector3.down,out var hit,200),"road ray");
                Check(world.y>=hit.point.y,"road below ground");
            }
        }
        if(surfaces.Count>0) Check(surfaces.SetEquals(new[]{"road_asphalt_new","road_gravel","road_rural_dirt","road_cobblestone"}),"surface mapping");
        Debug.Log("YMIR_CITY_MATERIALS "+surfaces.Count);
        {   // Road curves: a 90° arc of radius 60 m drawn with 6 OSM nodes, and an L corner.
            var arc=new System.Collections.Generic.List<Vector3>();
            for(int k=0;k<=5;k++){ float t=k*Mathf.PI/10; arc.Add(new Vector3(60*Mathf.Cos(t),0,60*Mathf.Sin(t))); }
            float Off(System.Collections.Generic.List<Vector3> pts){ float worst=0; foreach(var q in pts) worst=Mathf.Max(worst,Mathf.Abs(q.magnitude-60)); return worst; }
            var linear=new System.Collections.Generic.List<Vector3>();
            for(int k=0;k+1<arc.Count;k++) for(int j=0;j<=20;j++) linear.Add(Vector3.Lerp(arc[k],arc[k+1],j/20f));
            var smooth=CityImporter.SmoothRoad(arc);
            Check(Off(smooth)<.1f*Off(linear),"curve follows the arc "+Off(smooth)+" vs "+Off(linear));
            var corner=CityImporter.SmoothRoad(new System.Collections.Generic.List<Vector3>{new Vector3(0,0,0),new Vector3(40,0,0),new Vector3(40,0,40)});
            foreach(var q in corner) Check(Mathf.Abs(q.z)<1e-3f || Mathf.Abs(q.x-40)<1e-3f,"corner stays square "+q);
            Debug.Log("YMIR_CITY_CURVES arc error "+Off(smooth).ToString("0.000")+" m (straight segments "+Off(linear).ToString("0.000")+" m)");
        }
        {   // Building colliders: only around the players, kept for a while behind them, everywhere on request.
            var solid=grid.transform.Find("YmirLand City").GetComponent<CityColliders>();
            Check(solid && solid.Count>=45 && solid.ActiveCount==0,"colliders wait for a player");
            solid.useMainCamera=false; solid.radius=20; solid.margin=10;
            var house=solid.transform.GetChild(0).GetComponent<MeshRenderer>().bounds;
            bool Solid(Bounds b)=>Physics.Raycast(new Vector3(b.min.x+.5f,b.max.y+50,b.min.z+.5f),Vector3.down,out var top,500) && top.collider.GetComponentInParent<CityColliders>();
            var first=new GameObject("Player 1").transform; var second=new GameObject("Player 2").transform;
            solid.Refresh(); Physics.SyncTransforms();
            Check(solid.ActiveCount==0 && !Solid(house),"nothing solid without a player");
            first.position=house.center; CityColliders.AddFocus(first);
            solid.Refresh(); Physics.SyncTransforms(); int near=solid.ActiveCount;
            Check(near>0 && near<solid.Count && Solid(house),"solid around a player");
            var last=house; foreach(Transform t in solid.transform) { var b=t.GetComponent<MeshRenderer>().bounds; if((b.center-house.center).sqrMagnitude>(last.center-house.center).sqrMagnitude) last=b; }
            Check(!Solid(last),"far building is not solid");
            second.position=last.center; CityColliders.AddFocus(second); solid.Refresh(); Physics.SyncTransforms();
            Check(Solid(house) && Solid(last),"solid around both players");
            first.position=house.center+Vector3.right*(house.extents.x+25); solid.Refresh(); Physics.SyncTransforms();
            Check(Solid(house),"stays solid within the margin");
            first.position=last.center; solid.Refresh(); Physics.SyncTransforms();
            Check(!Solid(house) && Solid(last),"released behind the player");
            solid.Everywhere=true; solid.Refresh(); Check(solid.ActiveCount==solid.Count,"everywhere");
            solid.Everywhere=false; solid.Refresh(); Physics.SyncTransforms(); Check(!Solid(house) && Solid(last),"back to near players");
            CityColliders.RemoveFocus(first); CityColliders.RemoveFocus(second);
            UnityEngine.Object.DestroyImmediate(first.gameObject); UnityEngine.Object.DestroyImmediate(second.gameObject);
            CityImporter.AddColliders(solid.gameObject,BuildingColliders.None);
            Check(solid==null && grid.transform.Find("YmirLand City").GetComponentsInChildren<MeshCollider>(true).Length==0,"colliders removed");
            Debug.Log("YMIR_CITY_COLLIDERS_PASS "+near+" near one player");
        }
        Debug.Log("YMIR_CITY_ROADS_PASS 6 splines, lengths, vertex clearance, reload");
        var meshes=new System.Collections.Generic.List<MeshFilter>();
        var styles=new System.Collections.Generic.HashSet<string>();
        var addresses=JsonUtility.FromJson<Map>(File.ReadAllText(city)).buildings;
        var roofs=new System.Collections.Generic.HashSet<string>();
        var finishes=new System.Collections.Generic.HashSet<Material>();
        int doors=0, notched=0, split=0;
        Transform notchedMass=null, splitMass=null;
        foreach(Transform mass in grid.transform.Find("YmirLand City"))
        {
            meshes.Add(mass.GetComponent<MeshFilter>());
            if(!kits) continue;
            var facade=mass.GetChild(0);
            styles.Add(facade.name);
            var levels=mass.GetComponent<LODGroup>();
            Check(levels && levels.lodCount==2 && levels.GetLODs()[1].renderers.Length<levels.GetLODs()[0].renderers.Length,"two levels of detail "+mass.name);
            var painted=mass.GetComponent<MeshRenderer>().sharedMaterials[0];
            Check(painted.name.StartsWith("distant_"+facade.name+"_") && painted.mainTexture && AssetDatabase.Contains(painted.mainTexture),"distant windows "+mass.name);
            int pieces=0;
            foreach(Transform part in facade)
            {
                if(part.name!="roof_gabled" && part.name!="roof_hipped" && part.name!="roof_skillion") continue;
                var top=part.GetComponent<MeshRenderer>().bounds;
                Check(Mathf.Abs(top.max.y-mass.position.y-8)<.01f && Mathf.Abs(top.size.y-2)<.01f,"roof height");
                roofs.Add(part.name);
                pieces++;
                var owner=Array.Find(addresses,x=>x.id==mass.name);
                if(owner!=null && owner.rings[0].xz.Length>8) { notched++; if(!notchedMass) notchedMass=mass; }
            }
            if(pieces>1) { split++; if(!splitMass) splitMass=mass; }
            var door=facade.Find("door_wood");
            if(door)
            {
                var address=Array.Find(addresses,a=>a.id==mass.name);
                var v=address.rings[0].xz;
                int k=address.entrance_edge*2,j=(k+v.Length-2)%v.Length;
                var doorCenter=door.GetComponent<MeshFilter>().sharedMesh.bounds.center;
                float depth=grid.rows*grid.At(0,0).terrainData.size.z;
                float error=v[k]==v[j]?Mathf.Abs(doorCenter.x-v[k]):Mathf.Abs(depth-doorCenter.z-v[k+1]);
                Check(error<.5f,"door on selected exterior edge "+mass.name+" error "+error);
                if(!string.IsNullOrEmpty(address.entrance_road)) doors++;
            }
            foreach(var renderer in facade.GetComponentsInChildren<MeshRenderer>())
                foreach(var finish in renderer.sharedMaterials) finishes.Add(finish);
            var shell=mass.GetComponent<MeshRenderer>().sharedMaterials;
            if(shell.Length==2) finishes.Add(shell[1]);
            Check(facade.childCount>=2,"facade batches");
            foreach(var f in facade.GetComponentsInChildren<MeshFilter>())
                Check(AssetDatabase.Contains(f.sharedMesh) && f.sharedMesh.vertexCount>0,"facade reload");
        }
        if(kits && File.Exists(Path.Combine(folder,"textures/facade_brick_red/albedo.png")))
        {
            Check(finishes.Count>=10,"material diversity");
            foreach(var finish in finishes)
            {
                if(finish.name.StartsWith("window_interior")) continue;   // flat dark recess, no texture set
                Check(finish.mainTexture && AssetDatabase.Contains(finish.mainTexture),"color "+finish.name);
                foreach(var channel in new[]{"_BumpMap","_OcclusionMap","_MetallicGlossMap"})
                    Check(finish.GetTexture(channel) && AssetDatabase.Contains(finish.GetTexture(channel)),finish.name+channel);
            }
            Debug.Log("YMIR_CITY_PBR_PASS "+finishes.Count);
        }
        if(kits) Check(roofs.Count==3,"roof variants");
        if(kits) Check(notched>0,"pitched roofs on notched footprints");
        if(kits) Check(split>0,"split roofs on L footprints");
        Debug.Log("YMIR_CITY_ROOFS "+roofs.Count+" variants, "+notched+" on notched footprints, "+split+" split into rectangles");
        if(kits) Check(doors>=20,"street entrances "+doors);
        Debug.Log("YMIR_CITY_ENTRANCES "+doors);
        if(kits) Check(styles.Count==7,"styles "+styles.Count);
        Debug.Log("YMIR_CITY_KITS "+styles.Count);
        Check(meshes.Count==45,"reload");
        float width=grid.At(0,0).terrainData.size.x*2;
        int courtyards=0;
        foreach(var mf in meshes)
        {
            var m=mf.sharedMesh;
            Check(m && AssetDatabase.Contains(m) && mf.GetComponent<MeshRenderer>().sharedMaterial,"persistent mesh");
            var bounds=m.bounds;
            Check(bounds.min.x>=0 && bounds.min.z>=0 && bounds.max.x<=width && bounds.max.z<=width,"bounds");
            float lowest=float.PositiveInfinity;
            foreach (var vertex in m.vertices)
            {
                if (vertex.y!=bounds.min.y) continue;
                var p=mf.transform.TransformPoint(vertex);
                Check(Physics.Raycast(p+Vector3.up*100,Vector3.down,out var hit,200),"terrain collision");
                lowest=Mathf.Min(lowest,hit.point.y);
            }
            float raised=mf.transform.position.y-lowest;   // steep sites: on a foundation above the lowest corner
            Check(raised>-.01f && (raised<.06f || mf.transform.Find("Foundation")),$"ground {mf.name} {lowest} {mf.transform.position.y}");
            if(mf.gameObject.name!="osm:relation/700")continue;
            courtyards++;
            Check(bounds.center.x<width/2 && bounds.center.z>width/2 && Mathf.Abs(bounds.size.y-22)<.01f,"northwest");
            var vs=m.vertices;
            var ids=m.triangles;
            float roof=0;
            for(int i=0;i<ids.Length;i+=3){
                var a=vs[ids[i]];
                var normal=Vector3.Cross(vs[ids[i+1]]-a,vs[ids[i+2]]-a);
                Check(normal.y>=0,"roof direction");
                roof+=normal.y*.5f;
            }
            Check(Mathf.Abs(roof/(bounds.size.x*bounds.size.z)-(1-35f*35/(65*65)))<.001f,"courtyard area");
        }
        Check(courtyards==1,"courtyard");
        var light=new GameObject("Sun").AddComponent<Light>();
        light.type=LightType.Directional;
        light.transform.rotation=Quaternion.Euler(48,135,0);
        light.intensity=1.1f;
        RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;
        RenderSettings.ambientLight=new Color(.4f,.47f,.55f);
        var camera=new GameObject("Camera").AddComponent<Camera>();
        camera.orthographic=true;
        camera.orthographicSize=width*.51f;
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.backgroundColor=new Color(.06f,.095f,.14f);
        camera.transform.position=new Vector3(width,440,-width*1.35f);
        camera.transform.LookAt(new Vector3(width/2,15,-width/2));
        var target=new RenderTexture(1600,1000,24);
        camera.targetTexture=target;
        camera.Render();
        RenderTexture.active=target;
        var image=new Texture2D(1600,1000,TextureFormat.RGB24,false);
        image.ReadPixels(new Rect(0,0,1600,1000),0,0);
        image.Apply();
        File.WriteAllBytes(Path.Combine(work,"City.png"),image.EncodeToPNG());
        var center=roads[0].transform.TransformPoint(roads[0].Spline[roads[0].Spline.Count/2].Position);
        camera.orthographicSize=12;
        camera.transform.position=center+new Vector3(14,30,-14);
        camera.transform.LookAt(center);
        camera.Render();
        RenderTexture.active=target;
        image.ReadPixels(new Rect(0,0,1600,1000),0,0);
        image.Apply();
        File.WriteAllBytes(Path.Combine(work,"Pavement.png"),image.EncodeToPNG());
        if(oak)
        {
            var trees=grid.transform.Find("YmirLand Vegetation");
            var focus=trees.GetChild(19).position+Vector3.up*3;
            camera.orthographicSize=5;
            camera.transform.position=focus+new Vector3(6,6,-12);
            camera.transform.LookAt(focus);
            camera.Render();
            RenderTexture.active=target;
            image.ReadPixels(new Rect(0,0,1600,1000),0,0);
            image.Apply();
            File.WriteAllBytes(Path.Combine(work,"Oak.png"),image.EncodeToPNG());
            focus=trees.GetChild(20).position;
            camera.orthographicSize=48;
            camera.transform.position=focus+new Vector3(52,70,-90);
            camera.transform.LookAt(focus);
            camera.Render();
            RenderTexture.active=target;
            image.ReadPixels(new Rect(0,0,target.width,target.height),0,0);
            image.Apply();
            File.WriteAllBytes(Path.Combine(work,"Forest.png"),image.EncodeToPNG());
        }
        if(kits){
            var block=meshes.Find(f=>f.transform.GetChild(0).Find("roof_gabled")).GetComponent<Renderer>().bounds;
            camera.orthographicSize=21;
            camera.transform.position=block.center+new Vector3(22,15,-27);
            camera.transform.LookAt(block.center);
            camera.Render();
            RenderTexture.active=target;
            image.ReadPixels(new Rect(0,0,1600,1000),0,0);
            image.Apply();
            File.WriteAllBytes(Path.Combine(work,"Facade.png"),image.EncodeToPNG());
            foreach(var (shot,file) in new[]{(splitMass,"Split.png"),(notchedMass,"Notched.png")})
            {
                if(!shot) continue;
                notchedMass=shot;
                var box=notchedMass.GetComponent<Renderer>().bounds;
                foreach(var r in notchedMass.GetComponentsInChildren<Renderer>()) box.Encapsulate(r.bounds);
                camera.orthographicSize=18;
                camera.transform.position=box.center+new Vector3(-14,30,-26);
                camera.transform.LookAt(box.center);
                camera.Render();
                RenderTexture.active=target;
                image.ReadPixels(new Rect(0,0,1600,1000),0,0);
                image.Apply();
                File.WriteAllBytes(Path.Combine(work,file),image.EncodeToPNG());
                Debug.Log("YMIR_NOTCHED "+notchedMass.name+" mass "+notchedMass.GetComponent<Renderer>().bounds+" roof "+
                    notchedMass.GetChild(0).Find("roof_gabled")?.GetComponent<Renderer>().bounds);
            }
        }
        if(kits)
        {   // Night: a few warm, lit windows per facade, chosen the same way on every import.
            int lit=0,dark=0;
            Material glow=null;
            foreach(var r in grid.transform.Find("YmirLand City").GetComponentsInChildren<MeshRenderer>())
            {
                if(r.name=="window_interior_lit") { lit++; glow=r.sharedMaterial; }
                else if(r.name=="window_interior") dark++;
            }
            Check(lit>0 && dark>0,"lit and dark windows "+lit+"/"+dark);
            int painted=0, concrete=0;
            foreach(var r in grid.transform.Find("YmirLand City").GetComponentsInChildren<MeshRenderer>())
                foreach(var m in r.sharedMaterials)
                {
                    if(!m) continue;
                    if(m.name.StartsWith("facade_plaster_light__")) { painted++; Check(m.color.r>.8f && m.color.b<.35f,"painted render tint "+m.color); }
                    if(m.name.StartsWith("roof_metal_sheet__")) Check(m.color.g>.4f && m.color.r<.1f,"green roof "+m.color);
                    if(m.name=="facade_concrete" && r.transform.parent.parent.name.Length>0) concrete++;
                }
            Check(painted>0 && concrete>0,"facade materials from tags "+painted+"/"+concrete);
            Debug.Log("YMIR_CITY_FINISHES "+painted+" painted, "+concrete+" concrete facade batches");
            Check(glow && glow.IsKeywordEnabled("_EMISSION") && glow.GetColor("_EmissionColor").maxColorComponent>1,"window glow");
            light.intensity=.04f;
            RenderSettings.ambientLight=new Color(.035f,.045f,.07f);
            camera.backgroundColor=new Color(.01f,.015f,.03f);
            var block=meshes.Find(f=>f.transform.GetChild(0).Find("roof_gabled")).GetComponent<Renderer>().bounds;
            camera.orthographicSize=21;
            camera.transform.position=block.center+new Vector3(22,15,-27);
            camera.transform.LookAt(block.center);
            camera.Render();
            RenderTexture.active=target;
            image.ReadPixels(new Rect(0,0,1600,1000),0,0);
            image.Apply();
            File.WriteAllBytes(Path.Combine(work,"Night.png"),image.EncodeToPNG());
            int warm=0;
            foreach(var c in image.GetPixels32()) if(c.r>150 && c.r>c.b+50) warm++;
            Check(warm>500,"warm pixels at night "+warm);
            // The distant level keeps lit windows, by night and in the same places on every import.
            foreach(var g in grid.GetComponentsInChildren<LODGroup>()) if(g.transform.childCount>0 && g.transform.parent.name=="YmirLand City") g.ForceLOD(1);
            camera.Render();
            RenderTexture.active=target;
            image.ReadPixels(new Rect(0,0,1600,1000),0,0);
            image.Apply();
            File.WriteAllBytes(Path.Combine(work,"NightFar.png"),image.EncodeToPNG());
            int distant=0;
            foreach(var c in image.GetPixels32()) if(c.r>150 && c.r>c.b+50) distant++;
            Check(distant>warm/4,"warm pixels in the distance "+distant);
            Debug.Log("YMIR_CITY_NIGHT_FAR "+distant+" warm pixels");
            Debug.Log("YMIR_CITY_NIGHT "+lit+" lit and "+dark+" dark window batches, "+warm+" warm pixels");
        }
        Debug.Log("YMIR_CITY_PASS 45 buildings on 4 terrains, frame, courtyard, ground, reload");
    }
}
