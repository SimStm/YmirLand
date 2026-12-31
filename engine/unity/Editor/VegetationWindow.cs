using System.Collections.Generic;
using UnityEditor;
using UnityEditor.UIElements;
using UnityEngine;
using UnityEngine.UIElements;

namespace YmirLand.Editor
{
    public sealed class VegetationWindow : EditorWindow
    {
        [SerializeField] TerrainGrid grid;
        [SerializeField] List<TreeModel> models=new List<TreeModel>();

        [MenuItem("Tools/YmirLand/Import Vegetation...")]
        static void Open()
        {
            var window=GetWindow<VegetationWindow>("YmirLand Trees");
            window.minSize=new Vector2(400,260);
            if(Selection.activeGameObject) window.grid=Selection.activeGameObject.GetComponent<TerrainGrid>();
            window.Draw();
        }

        void OnEnable() => Undo.undoRedoPerformed+=Draw;
        void OnDisable() => Undo.undoRedoPerformed-=Draw;
        public void CreateGUI() => Draw();

        void Draw()
        {
            var root=rootVisualElement; root.Clear();
            root.style.paddingLeft=root.style.paddingRight=root.style.paddingTop=root.style.paddingBottom=8;
            var palette=new CityImporter.TreePalette{models=models};
            var plant=new Button(Plant){text="Choose city.json and plant",style={marginTop=8,height=26}};
            var field=new ObjectField("Terrain grid"){objectType=typeof(TerrainGrid),value=grid};
            field.RegisterValueChangedCallback(e=> { grid=(TerrainGrid)e.newValue; plant.SetEnabled(grid && palette.Any); });
            root.Add(field);
            root.Add(new HelpBox("The map says where the trees are, how many and how tall. Each tree takes a model of its type, or one of the type Any. Without either it is left out. A tree without a height gets 7 m.",HelpBoxMessageType.Info));
            root.Add(new TreeList(this,models,Draw));
            plant.SetEnabled(grid && palette.Any); root.Add(plant);
        }

        void Plant()
        {
            string path=EditorUtility.OpenFilePanel("Select city.json","","json");
            if(string.IsNullOrEmpty(path)) return;
            try
            {
                var made=CityImporter.Import(path,grid,false,new CityImporter.TreePalette{models=models});
                if(!made) { EditorUtility.DisplayDialog("YmirLand","This map has no tree points.","OK"); return; }
                Undo.RegisterCreatedObjectUndo(made,"Plant YmirLand trees");
                Selection.activeGameObject=made;
            }
            catch(System.Exception e) { EditorUtility.DisplayDialog("YmirLand",e.Message,"OK"); }
        }
    }
}
