using System;
using System.Collections.Generic;
using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>What the Editor keeps about a world that was split into tiles, in the folder of the tiles: how they were
    /// made and from what, to tell later whether they are up to date. The game does not need it.</summary>
    public sealed class WorldFile : ScriptableObject
    {
        /// <summary>A file that tiles are made from. The tile is its number, or -1 when it counts for all of them.</summary>
        [Serializable] public struct Input { public string guid, hash; public int tile; }
        /// <summary>A part of a road map, and the tiles that got roads of it.</summary>
        [Serializable] public sealed class Part { public string guid, hash; public int[] tiles; }
        /// <summary>A layer or picture that only one tile uses, so it leaves the memory with that tile.</summary>
        [Serializable] public struct Lone { public string path; public int tile; }

        public string unity;            // version of the Editor that made the tiles. The hashes of another one say nothing
        public string home;             // guid of the scene with the TerrainStreamer
        public int farDetail;
        public bool keepSplines;
        public int quads;               // on a side of the light meshes
        public string whole="";         // why this world is kept in one scene and cannot be opened tile by tile. Empty when it can
        public string[] ground=Array.Empty<string>();      // guid of the terrain data of each tile
        public List<Input> inputs=new List<Input>();
        public List<Part> parts=new List<Part>();
        public List<Lone> lone=new List<Lone>();
        public List<string> folders=new List<string>();    // folders under the grid, also those that are empty while only some tiles are open
        public List<int> open=new List<int>();             // tiles in the scene that is being edited. None: all
        public string opened="";                           // hash of that scene when it was opened
    }
}
