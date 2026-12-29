using System.IO;
using UnityEditor;

namespace YmirLand.Editor
{
    /// <summary>Where the package is and where it writes.</summary>
    public static class Places
    {
        /// <summary>Everything the importer makes goes here.</summary>
        public const string Output="Assets/SIMSDEV/YmirLand";

        /// <summary>The folder of this package, with a slash at the end, also when somebody copied it into Assets.</summary>
        public static string Package
        {
            get
            {
                if(package!=null) return package;
                var info=UnityEditor.PackageManager.PackageInfo.FindForAssembly(typeof(Places).Assembly);
                if(info!=null) return package=info.assetPath+"/";
                // Outside Packages, the assembly file sits in the Editor folder.
                string own=UnityEditor.Compilation.CompilationPipeline.GetAssemblyDefinitionFilePathFromAssemblyName(typeof(Places).Assembly.GetName().Name);
                return package=string.IsNullOrEmpty(own)?Output+"/":Path.GetDirectoryName(Path.GetDirectoryName(own)).Replace('\\','/')+"/";
            }
        }
        static string package;

        /// <summary>Makes a new folder in Output and says its path: Terrain, Terrain 1, Terrain 2...</summary>
        public static string NewFolder(string name)
        {
            string path=Free(name), guid=AssetDatabase.CreateFolder(Output,Path.GetFileName(path));
            if(string.IsNullOrEmpty(guid)) throw new IOException("Could not create "+path);
            return AssetDatabase.GUIDToAssetPath(guid);
        }

        /// <summary>A path in Output that nothing uses yet.</summary>
        public static string Free(string name)
        {
            string at="Assets";
            foreach(string part in Output.Substring(at.Length+1).Split('/'))
            {
                if(!AssetDatabase.IsValidFolder(at+"/"+part)) AssetDatabase.CreateFolder(at,part);
                at+="/"+part;
            }
            return AssetDatabase.GenerateUniqueAssetPath(Output+"/"+name);
        }
    }
}
