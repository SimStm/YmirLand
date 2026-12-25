// The colors of the ground beyond the Base Map Distance, baked by Unity from up to eight layers at once. The one of Unity knows four, and leaves the others black.
Shader "Hidden/Ymir/Terrain (Base Map Gen)"
{
    Properties
    {
        [HideInInspector] _Control0 ("Control", 2D) = "" {}
        [HideInInspector] _Control1 ("Control", 2D) = "" {}
        [HideInInspector] _Splat0 ("Layer 0", 2D) = "white" {}
        [HideInInspector] _Mask0 ("Mask 0", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic0 ("Metallic 0", Float) = 0
        [HideInInspector] _Smoothness0 ("Smoothness 0", Float) = 1
        [HideInInspector] _Splat1 ("Layer 1", 2D) = "white" {}
        [HideInInspector] _Mask1 ("Mask 1", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic1 ("Metallic 1", Float) = 0
        [HideInInspector] _Smoothness1 ("Smoothness 1", Float) = 1
        [HideInInspector] _Splat2 ("Layer 2", 2D) = "white" {}
        [HideInInspector] _Mask2 ("Mask 2", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic2 ("Metallic 2", Float) = 0
        [HideInInspector] _Smoothness2 ("Smoothness 2", Float) = 1
        [HideInInspector] _Splat3 ("Layer 3", 2D) = "white" {}
        [HideInInspector] _Mask3 ("Mask 3", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic3 ("Metallic 3", Float) = 0
        [HideInInspector] _Smoothness3 ("Smoothness 3", Float) = 1
        [HideInInspector] _Splat4 ("Layer 4", 2D) = "white" {}
        [HideInInspector] _Mask4 ("Mask 4", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic4 ("Metallic 4", Float) = 0
        [HideInInspector] _Smoothness4 ("Smoothness 4", Float) = 1
        [HideInInspector] _Splat5 ("Layer 5", 2D) = "white" {}
        [HideInInspector] _Mask5 ("Mask 5", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic5 ("Metallic 5", Float) = 0
        [HideInInspector] _Smoothness5 ("Smoothness 5", Float) = 1
        [HideInInspector] _Splat6 ("Layer 6", 2D) = "white" {}
        [HideInInspector] _Mask6 ("Mask 6", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic6 ("Metallic 6", Float) = 0
        [HideInInspector] _Smoothness6 ("Smoothness 6", Float) = 1
        [HideInInspector] _Splat7 ("Layer 7", 2D) = "white" {}
        [HideInInspector] _Mask7 ("Mask 7", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic7 ("Metallic 7", Float) = 0
        [HideInInspector] _Smoothness7 ("Smoothness 7", Float) = 1
        [HideInInspector] _DstBlend ("DstBlend", Float) = 0
    }
    SubShader
    {
        Tags { "SplatCount" = "8" }
        ZTest Always Cull Off ZWrite Off
        Blend One [_DstBlend]
        HLSLINCLUDE
        #pragma target 4.5
        #pragma vertex Vert
        #include "UnityCG.cginc"
        Texture2D _Control0, _Control1; SamplerState sampler_Control0, sampler_linear_repeat;
        #define YMIR_LAYER(n) Texture2D _Splat##n, _Mask##n; float4 _Splat##n##_ST, _DiffuseRemapScale##n, _MaskMapRemapOffset##n, _MaskMapRemapScale##n; float _Metallic##n, _Smoothness##n, _LayerHasMask##n;
        YMIR_LAYER(0) YMIR_LAYER(1) YMIR_LAYER(2) YMIR_LAYER(3) YMIR_LAYER(4) YMIR_LAYER(5) YMIR_LAYER(6) YMIR_LAYER(7)
        struct Varyings { float4 position : SV_POSITION; float2 place : TEXCOORD0; };
        Varyings Vert(appdata_img v) { Varyings o; o.position = UnityObjectToClipPos(v.vertex); o.place = v.texcoord; return o; }
        // Colors and smoothness, and metallic. A layer without a mask has its smoothness in the alpha of its colors.
        #define YMIR_ADD_LAYER(n, w) { float2 at = i.place * _Splat##n##_ST.xy + _Splat##n##_ST.zw; float4 c = _Splat##n.Sample(sampler_linear_repeat, at), m = _Mask##n.Sample(sampler_linear_repeat, at) * _MaskMapRemapScale##n + _MaskMapRemapOffset##n; \
            color += w * float4(c.rgb * _DiffuseRemapScale##n.rgb, lerp(c.a * _Smoothness##n, m.a, _LayerHasMask##n)); metallic += w * lerp(_Metallic##n, m.r, _LayerHasMask##n); }
        void Mix(Varyings i, out float4 color, out float metallic)
        {
            float4 a = _Control0.Sample(sampler_Control0, i.place), b = _Control1.Sample(sampler_Control0, i.place); color = 0; metallic = 0;
            YMIR_ADD_LAYER(0, a.x) YMIR_ADD_LAYER(1, a.y) YMIR_ADD_LAYER(2, a.z) YMIR_ADD_LAYER(3, a.w) YMIR_ADD_LAYER(4, b.x) YMIR_ADD_LAYER(5, b.y) YMIR_ADD_LAYER(6, b.z) YMIR_ADD_LAYER(7, b.w)
        }
        ENDHLSL
        Pass
        {
            Tags { "Name" = "_MainTex" "Format" = "ARGB32" "Size" = "1" }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma fragment Frag
            float4 Frag(Varyings i) : SV_Target { float4 color; float metallic; Mix(i, color, metallic); return color; }
            ENDHLSL
        }
        Pass
        {
            Tags { "Name" = "_MetallicTex" "Format" = "R8" "Size" = "1/4" "EmptyColor" = "FF000000" }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma fragment Frag
            float4 Frag(Varyings i) : SV_Target { float4 color; float metallic; Mix(i, color, metallic); return metallic; }
            ENDHLSL
        }
    }
}
