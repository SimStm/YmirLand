using System;
using UnityEngine;

namespace YmirLand
{
    /// <summary>The root of a tile that TerrainStreamer loads and unloads. Made by Tools ▸ YmirLand ▸ Stream Terrain Grid.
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
    }
}
