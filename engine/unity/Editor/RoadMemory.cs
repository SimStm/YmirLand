using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>Memory Arcade Road Builder needs for the roads of a map, and what to say when that is more than there is.
    /// Measured with street objects: 33.5 GB for 48,000 roads. ymirland/build_cost.py has the same numbers.</summary>
    internal static class RoadMemory
    {
        internal static float Needs(int roads) => 3+roads*.00065f;

        internal static float Total => SystemInfo.systemMemorySize/1024f;

#if UNITY_EDITOR_WIN
        [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
        struct Status { public uint length, load; public ulong total, free, page, freePage, address, freeAddress, extended; }
        [System.Runtime.InteropServices.DllImport("kernel32.dll")]
        static extern bool GlobalMemoryStatusEx(ref Status status);
#endif

        /// <summary>What the Editor can have now, in GB: free memory and what it already holds. All of it where that is not known.</summary>
        internal static float Available
        {
            get
            {
#if UNITY_EDITOR_WIN
                var status=new Status{length=64};
                if(GlobalMemoryStatusEx(ref status) && status.total>0)
                    using(var own=System.Diagnostics.Process.GetCurrentProcess())
                        return Mathf.Min(Total,(float)((status.free+(double)own.WorkingSet64)/(1<<30)));
#endif
                return Total;
            }
        }

        internal static string Note(int roads,float total,float available,bool parts)
        {
            float needs=Needs(roads);
            return $"Arcade Road Builder needs about {needs:0} GB of memory for these {roads:N0} roads in one piece. "+
                (needs>total ? $"This computer has {total:0} GB" : $"About {available:0} of the {total:0} GB of this computer are available now")+
                ", so Unity could get very slow or close before the end.\n\n"+
                (parts ? "Import in Parts divides the map into scenes. Each one is saved and unloaded before the next one starts, so memory only has to hold one part. You can stop at any time, or close Unity, and continue later. The next window has the choices ready."
                    : needs>total ? "Import a smaller area or fewer roads, or update Arcade Road Builder: newer versions can import a map in parts, with little memory." : "Close other programs, or import a smaller area or fewer roads.");
        }
    }
}
