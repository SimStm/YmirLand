using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    public enum BuildingColliders
    {
        /// <summary>Buildings are only drawn.</summary>
        None,
        /// <summary>Solid only around the players, see CityColliders.</summary>
        NearPlayers,
        /// <summary>Always solid.</summary>
        Everywhere
    }

    public static partial class CityImporter
    {
        const string CollidersMenu="Tools/YmirLand/Building Colliders/";

        /// <summary>Which colliders the next building import gets.</summary>
        public static BuildingColliders Colliders
        {
            get => (BuildingColliders)SessionState.GetInt("YmirLand.Colliders",(int)BuildingColliders.NearPlayers);
            set => SessionState.SetInt("YmirLand.Colliders",(int)value);
        }

        static bool Tick(string item,BuildingColliders mode) { Menu.SetChecked(CollidersMenu+item,Colliders==mode); return true; }

        [MenuItem(CollidersMenu+"None",false,45)] static void NoColliders() => Colliders=BuildingColliders.None;
        [MenuItem(CollidersMenu+"None",true)] static bool NoCollidersCheck() => Tick("None",BuildingColliders.None);
        [MenuItem(CollidersMenu+"Near Players",false,46)] static void NearColliders() => Colliders=BuildingColliders.NearPlayers;
        [MenuItem(CollidersMenu+"Near Players",true)] static bool NearCollidersCheck() => Tick("Near Players",BuildingColliders.NearPlayers);
        [MenuItem(CollidersMenu+"Everywhere",false,47)] static void AllColliders() => Colliders=BuildingColliders.Everywhere;
        [MenuItem(CollidersMenu+"Everywhere",true)] static bool AllCollidersCheck() => Tick("Everywhere",BuildingColliders.Everywhere);

        /// <summary>Gives the buildings of an imported city their colliders, or changes or removes the ones they have. The
        /// plain mass of each building is used, never the facade modules.</summary>
        public static CityColliders AddColliders(GameObject city,BuildingColliders mode)
        {
            if(!city) throw new ArgumentNullException(nameof(city));
            var all=new List<MeshCollider>();
            void Body(GameObject part)
            {
                var filter=part.GetComponent<MeshFilter>();
                if(!filter || !filter.sharedMesh) return;
                var collider=part.GetComponent<MeshCollider>();
                if(mode==BuildingColliders.None) { if(collider) UnityEngine.Object.DestroyImmediate(collider); return; }
                if(!collider) collider=part.AddComponent<MeshCollider>();
                collider.enabled=false; collider.sharedMesh=filter.sharedMesh;
                all.Add(collider);
            }
            foreach(Transform building in city.transform)
            {
                Body(building.gameObject);
                var foundation=building.Find("Foundation");
                if(foundation) Body(foundation.gameObject);
            }
            var owner=city.GetComponent<CityColliders>();
            if(mode==BuildingColliders.None) { if(owner) UnityEngine.Object.DestroyImmediate(owner); return null; }
            if(!owner) owner=city.AddComponent<CityColliders>();
            owner.Set(all.ToArray(),mode==BuildingColliders.Everywhere);
            EditorUtility.SetDirty(owner);
            return owner;
        }
    }
}
