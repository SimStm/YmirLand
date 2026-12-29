using System;
using System.Collections.Generic;
using UnityEngine;

namespace YmirLand
{
    /// Hides the line where the meshes of this object touch the ground or another mesh: near the contact the two pictures melt into each other.
    /// Needs Unity 6000.0 or newer (it does nothing before) and a perspective camera. Costs nothing while no object has it.
    [ExecuteAlways, DisallowMultipleComponent, AddComponentMenu("YmirLand/Ymir Seam")]
    public sealed class YmirSeam : MonoBehaviour
    {
        [Range(.02f, 1), Tooltip("How far the blend reaches from the contact, in metres. A small object limits it by itself.")]
        public float width = .25f;
        [SerializeField, HideInInspector] Shader shader; // Kept here so that a build includes it.

        /// Turns the effect off for every camera, without touching the objects.
        public static bool Show = true;
        /// How uneven the edge of the blend is, from 0 to 1.
        public static float Uneven = .7f;
        /// Contacts below this height of the world are left alone. Set it to the level of the water: a blend under it would show through as a blur along the shore.
        public static float Floor = float.NegativeInfinity;
        /// True when the first object appears, false when the last one goes. The parts for URP and HDRP listen to it.
        public static event Action<bool> Used;
        public static bool Any => All.Count > 0;

        internal static readonly List<YmirSeam> All = new List<YmirSeam>();
        internal struct Part { public Renderer renderer; public int[] solid; }
        internal Part[] parts;
        internal float size;
        internal Shader Shader => shader;

        void OnEnable()
        {
#if UNITY_EDITOR
            if (!shader) shader = Shader.Find("Hidden/YmirLand/Seam");
#endif
            Refresh();
            All.Add(this);
            if (All.Count == 1) Used?.Invoke(true);
        }

        void OnDisable()
        {
            All.Remove(this);
            if (All.Count == 0) Used?.Invoke(false);
        }

        /// Call it after adding or removing renderers or materials below this object.
        public void Refresh()
        {
            var found = new List<Part>(); size = 0;
            foreach (var r in GetComponentsInChildren<Renderer>())
            {
                if (!(r is MeshRenderer) && !(r is SkinnedMeshRenderer)) continue;
                var solid = new List<int>(); var materials = r.sharedMaterials;
                for (int i = 0; i < materials.Length; i++) if (materials[i] && materials[i].renderQueue < 2450) solid.Add(i); // Leaves and glass have no clear contact.
                if (solid.Count == 0) continue;
                found.Add(new Part { renderer = r, solid = solid.ToArray() });
                size = Mathf.Max(size, Middle(Vector3.Scale(r.localBounds.size, r.transform.lossyScale)));
            }
            parts = found.ToArray();
        }

        // A blend wider than the object would wash it out. The middle side of its box is the thickness of a post and the breadth of a slab.
        static float Middle(Vector3 v)
        {
            v = new Vector3(Mathf.Abs(v.x), Mathf.Abs(v.y), Mathf.Abs(v.z));
            return v.x + v.y + v.z - Mathf.Max(v.x, v.y, v.z) - Mathf.Min(v.x, v.y, v.z);
        }
    }
}
