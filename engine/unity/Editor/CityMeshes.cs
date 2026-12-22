using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>Main object of an import's Meshes.asset. It only exists to keep the file binary: most projects save
    /// assets as text, and the meshes of a dense 2 km district then take 25 GB and many minutes.</summary>
    [PreferBinarySerialization]
    sealed class CityMeshes : ScriptableObject { }
}
