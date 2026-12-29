using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using YmirLand.Editor;

namespace YmirLand.Tests
{
    public class PlacesTests
    {
        [Test] public void ThePackageFindsItsOwnFiles()
        {
            Assert.IsNotNull(AssetDatabase.LoadAssetAtPath<GameObject>(Places.Package+"Kit/house/kit.fbx"));
            Assert.IsNotNull(AssetDatabase.LoadAssetAtPath<Texture2D>(Places.Package+"Ground/grass_color.jpg"));
        }

        [Test] public void EveryImportGetsAFolderOfItsOwn()
        {
            string a=Places.NewFolder("Test folder"), b=Places.NewFolder("Test folder");
            try
            {
                StringAssert.StartsWith("Assets/SIMSDEV/YmirLand/",a); Assert.AreNotEqual(a,b);
                Assert.IsTrue(AssetDatabase.IsValidFolder(a) && AssetDatabase.IsValidFolder(b));
            }
            finally { AssetDatabase.DeleteAsset(a); AssetDatabase.DeleteAsset(b); }
        }
    }
}
