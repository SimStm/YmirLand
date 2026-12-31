using System;
using UnityEngine;

namespace YmirLand
{
    /// <summary>The root of a tile that TerrainStreamer loads and unloads. Made by Tools ▸ YmirLand ▸ Split World into Tiles.
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class StreamedTile : MonoBehaviour
    {
        public Terrain terrain;
        public TerrainCollider ground;
        [Tooltip("What stands on the ground: roads, buildings, trees. Switched on a few at a time.")]
        public GameObject[] content=Array.Empty<GameObject>();
        [Tooltip("Assets that leave the memory with this tile, unless another loaded tile has them in its list too.")]
        public UnityEngine.Object[] own=Array.Empty<UnityEngine.Object>();

        /// <summary>Things that stand close together and come and go as one.</summary>
        [Serializable] public struct Cell { public Rect area; public GameObject[] items; }   // seen from above, from the root
        /// <summary>What is in one folder of the world.</summary>
        [Serializable] public struct Group { public string name; public Cell[] cells; }
        [HideInInspector] public Group[] groups=Array.Empty<Group>();   // the content once more, for the distances of TerrainStreamer
    }
}
