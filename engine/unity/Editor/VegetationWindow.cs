using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    public sealed class VegetationWindow : EditorWindow
    {
        TerrainGrid grid;
        GameObject model, broadleaved, needleleaved, palm;

        [MenuItem("Tools/YmirLand/Import Vegetation...")]
        static void Open()
        {
            var window=GetWindow<VegetationWindow>("YmirLand Trees");
            if(Selection.activeGameObject) window.grid=Selection.activeGameObject.GetComponent<TerrainGrid>();
        }

        void OnGUI()
        {
            grid=(TerrainGrid)EditorGUILayout.ObjectField("Terrain grid",grid,typeof(TerrainGrid),true);
            model=(GameObject)EditorGUILayout.ObjectField("Fallback model",model,typeof(GameObject),false);
            broadleaved=(GameObject)EditorGUILayout.ObjectField("Broadleaved",broadleaved,typeof(GameObject),false);
            needleleaved=(GameObject)EditorGUILayout.ObjectField("Needleleaved",needleleaved,typeof(GameObject),false);
            palm=(GameObject)EditorGUILayout.ObjectField("Palm",palm,typeof(GameObject),false);
            EditorGUILayout.HelpBox("One linked prefab per mapped tree, chosen by its leaf class (genus, species or leaf_type in OSM). "+
                "Trees of an empty class use the fallback; without it they are skipped. Missing heights default to 7 m.",MessageType.Info);
            var palette=new CityImporter.TreePalette{fallback=model,broadleaved=broadleaved,needleleaved=needleleaved,palm=palm};
            using(new EditorGUI.DisabledScope(!grid || !palette.Any))
            {
                if(!GUILayout.Button("Choose city.json and plant")) return;
                string path=EditorUtility.OpenFilePanel("Select city.json","","json");
                if(string.IsNullOrEmpty(path)) return;
                try
                {
                    var root=CityImporter.Import(path,grid,false,palette);
                    if(!root) { EditorUtility.DisplayDialog("YmirLand","This map has no tree points.","OK"); return; }
                    Undo.RegisterCreatedObjectUndo(root,"Plant YmirLand trees");
                    Selection.activeGameObject=root;
                }
                catch(System.Exception e) { EditorUtility.DisplayDialog("YmirLand",e.Message,"OK"); }
            }
        }
    }
}
