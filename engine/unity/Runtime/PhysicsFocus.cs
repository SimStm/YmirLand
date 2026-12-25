using UnityEngine;

namespace YmirLand
{
    /// <summary>Put it on a player, a vehicle or a camera: buildings around it are solid. See CityColliders.</summary>
    [DisallowMultipleComponent]
    public sealed class PhysicsFocus : MonoBehaviour
    {
        [Tooltip("Metres around this object where buildings are solid. 0 uses the distance of the city."), Min(0)]
        [SerializeField] float radius;

        public float Radius
        {
            get => radius;
            set { radius=value; if(isActiveAndEnabled) CityColliders.AddFocus(transform,radius); }
        }

        void OnEnable() => CityColliders.AddFocus(transform,radius);
        void OnDisable() => CityColliders.RemoveFocus(transform);
    }
}
