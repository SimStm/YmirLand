// Position in the world of what each pixel sees, for the measure of SeamMotion.
Shader "Hidden/SeamPlace"
{
    SubShader
    {
        Pass
        {
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "UnityCG.cginc"
            float4x4 _SeamVP; struct P { float4 at : SV_POSITION; float3 world : TEXCOORD0; };
            P V(float4 p : POSITION) { P o; o.world = mul(unity_ObjectToWorld, float4(p.xyz, 1)).xyz; o.at = mul(_SeamVP, float4(o.world, 1)); return o; }
            float4 F(P i) : SV_Target { return float4(i.world, 1); }
            ENDHLSL
        }
    }
}
