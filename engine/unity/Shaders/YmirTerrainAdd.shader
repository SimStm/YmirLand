// Layers 9 and up of Ymir/Terrain, added to the first eight.
// Terrain layers without a visible repeat, seen from the side on steep ground, and mixed by their heights. Up to eight layers in one pass.
Shader "Hidden/Ymir/Terrain (Add Pass)"
{
    Properties
    {
        [Header(Between Layers)]
        _HeightBlend ("Heights Decide (Blue of the Mask)", Range(0, 1)) = 1
        _HeightBand ("Width of the Border", Range(.02, 1)) = .3
        [Header(Steep Ground)]
        _SideFrom ("Seen From the Side Above This Slope", Range(.4, 2)) = .8
        _SideBand ("Softness", Range(.02, .5)) = .18
        _SideTurn ("Turn on the Sides", Range(0, 1)) = .06
        [Header(Hide the Repeat)]
        _Cells ("Cells per Tile", Range(.3, 4)) = 1.1
        _Seam ("Seam Width", Range(.02, .5)) = .22
        _Ragged ("Seam Raggedness", Range(0, 2)) = 1
        _Resize ("Change of Size", Range(0, .4)) = .12
        [Header(Each Layer)]
        _TurnA ("Turn, Layers 1 to 4", Vector) = (1,1,1,1)
        _TurnB ("Turn, Layers 5 to 8", Vector) = (1,1,1,1)
        _SideA ("From the Side, Layers 1 to 4 (0 or 1)", Vector) = (1,1,1,1)
        _SideB ("From the Side, Layers 5 to 8 (0 or 1)", Vector) = (1,1,1,1)
        [Header(Relief)]
        [Toggle(_RELIEF)] _UseRelief ("Show Relief (Blue of the Mask)", Float) = 0
        _ReliefA ("Depth in Meters, Layers 1 to 4", Vector) = (.05,.05,.05,.05)
        _ReliefB ("Depth in Meters, Layers 5 to 8", Vector) = (.05,.05,.05,.05)
        _ReliefFar ("Gone at This Distance", Range(2, 200)) = 30
        _ReliefStep ("Texels per Step (Low Is Finer)", Range(1, 8)) = 3
        _ReliefMost ("Most Steps", Range(4, 64)) = 24

        [Header(Picture of the Map)]
        [NoScaleOffset] _Picture ("Picture Laid over the Whole Grid", 2D) = "grey" {}
        _PictureFar ("How Much of It Far Away", Range(0, 1)) = 0
        _PictureNear ("How Much of It Nearby", Range(0, 1)) = 0
        _PictureFrom ("Grows from This Distance", Float) = 100
        _PictureTo ("Until This One", Float) = 1200
        [HideInInspector] _PictureArea ("West, South, 1/Width, 1/Depth", Vector) = (0,0,1,1)

        // Set by the terrain.
        [HideInInspector] _Control0 ("Control 0", 2D) = "black" {}
        [HideInInspector] _Control1 ("Control 1", 2D) = "black" {}
        [HideInInspector] _Splat0 ("Layer 0", 2D) = "grey" {}
        [HideInInspector] _Normal0 ("Normal 0", 2D) = "bump" {}
        [HideInInspector] _Mask0 ("Mask 0", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic0 ("Metallic 0", Range(0, 1)) = 0
        [HideInInspector] _Smoothness0 ("Smoothness 0", Range(0, 1)) = 0
        [HideInInspector] _Splat1 ("Layer 1", 2D) = "grey" {}
        [HideInInspector] _Normal1 ("Normal 1", 2D) = "bump" {}
        [HideInInspector] _Mask1 ("Mask 1", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic1 ("Metallic 1", Range(0, 1)) = 0
        [HideInInspector] _Smoothness1 ("Smoothness 1", Range(0, 1)) = 0
        [HideInInspector] _Splat2 ("Layer 2", 2D) = "grey" {}
        [HideInInspector] _Normal2 ("Normal 2", 2D) = "bump" {}
        [HideInInspector] _Mask2 ("Mask 2", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic2 ("Metallic 2", Range(0, 1)) = 0
        [HideInInspector] _Smoothness2 ("Smoothness 2", Range(0, 1)) = 0
        [HideInInspector] _Splat3 ("Layer 3", 2D) = "grey" {}
        [HideInInspector] _Normal3 ("Normal 3", 2D) = "bump" {}
        [HideInInspector] _Mask3 ("Mask 3", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic3 ("Metallic 3", Range(0, 1)) = 0
        [HideInInspector] _Smoothness3 ("Smoothness 3", Range(0, 1)) = 0
        [HideInInspector] _Splat4 ("Layer 4", 2D) = "grey" {}
        [HideInInspector] _Normal4 ("Normal 4", 2D) = "bump" {}
        [HideInInspector] _Mask4 ("Mask 4", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic4 ("Metallic 4", Range(0, 1)) = 0
        [HideInInspector] _Smoothness4 ("Smoothness 4", Range(0, 1)) = 0
        [HideInInspector] _Splat5 ("Layer 5", 2D) = "grey" {}
        [HideInInspector] _Normal5 ("Normal 5", 2D) = "bump" {}
        [HideInInspector] _Mask5 ("Mask 5", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic5 ("Metallic 5", Range(0, 1)) = 0
        [HideInInspector] _Smoothness5 ("Smoothness 5", Range(0, 1)) = 0
        [HideInInspector] _Splat6 ("Layer 6", 2D) = "grey" {}
        [HideInInspector] _Normal6 ("Normal 6", 2D) = "bump" {}
        [HideInInspector] _Mask6 ("Mask 6", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic6 ("Metallic 6", Range(0, 1)) = 0
        [HideInInspector] _Smoothness6 ("Smoothness 6", Range(0, 1)) = 0
        [HideInInspector] _Splat7 ("Layer 7", 2D) = "grey" {}
        [HideInInspector] _Normal7 ("Normal 7", 2D) = "bump" {}
        [HideInInspector] _Mask7 ("Mask 7", 2D) = "grey" {}
        [HideInInspector] [Gamma] _Metallic7 ("Metallic 7", Range(0, 1)) = 0
        [HideInInspector] _Smoothness7 ("Smoothness 7", Range(0, 1)) = 0
        [HideInInspector] _MainTex ("Base Map", 2D) = "grey" {}
        [HideInInspector] _BaseColor ("Colour", Color) = (1,1,1,1)
        [HideInInspector] _TerrainHolesTexture ("Holes", 2D) = "white" {}
    }

    // HDRP draws at most eight layers. Without this part it would paint the ground with the pink of a missing shader when Draw Instanced is off.
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.high-definition": "17.0" }
        Tags { "RenderPipeline" = "HDRenderPipeline" "TerrainCompatible" = "True" }
        Pass
        {
            Name "Nothing"
            Tags { "LightMode" = "YmirNothing" }
            ZWrite Off ZTest Never ColorMask 0
            HLSLPROGRAM
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Vert
            #pragma fragment Frag
            float4 Vert() : SV_Position { return 0; }
            float4 Frag() : SV_Target { return 0; }
            ENDHLSL
        }
    }
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "Queue" = "Geometry-99" "IgnoreProjector" = "True" "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "UniversalMaterialType" = "Lit" "TerrainCompatible" = "True" "SplatCount" = "8" }

        Pass
        {
            Name "ForwardLit"
            Blend One One
            ZWrite Off
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #define YMIR_LIT 1
            #define YMIR_ADD 1
            #pragma target 4.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fragment _ _LIGHT_COOKIES
            #pragma multi_compile_fog
            #pragma multi_compile_fragment _ _DBUFFER_MRT1 _DBUFFER_MRT2 _DBUFFER_MRT3
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BLENDING
            #pragma multi_compile _ LIGHTMAP_SHADOW_MIXING
            #pragma multi_compile _ SHADOWS_SHADOWMASK
            #pragma multi_compile _ DIRLIGHTMAP_COMBINED
            #pragma multi_compile _ LIGHTMAP_ON
            #if UNITY_VERSION >= 60000100
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #else
            #pragma multi_compile _ _FORWARD_PLUS
            #endif
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/ProbeVolumeVariants.hlsl"
            #pragma multi_compile_instancing
            #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap
            #pragma shader_feature_local_fragment _RELIEF
            #pragma multi_compile_fragment _ _ALPHATEST_ON
            #include "YmirTerrainUrp.hlsl"
            ENDHLSL
        }

        Pass
        {
            Name "GBuffer"
            Blend One One
            ZWrite Off
            Tags { "LightMode" = "UniversalGBuffer" }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #define YMIR_LIT 1
            #define YMIR_ADD 1
            #define YMIR_GBUFFER 1
            #pragma target 4.5
            #pragma exclude_renderers gles3 glcore
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT
            #pragma multi_compile_fragment _ _RENDER_PASS_ENABLED
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/RenderingLayers.hlsl"
            #pragma multi_compile_fragment _ _DBUFFER_MRT1 _DBUFFER_MRT2 _DBUFFER_MRT3
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BLENDING
            #pragma multi_compile _ LIGHTMAP_SHADOW_MIXING
            #pragma multi_compile _ SHADOWS_SHADOWMASK
            #pragma multi_compile _ DIRLIGHTMAP_COMBINED
            #pragma multi_compile _ LIGHTMAP_ON
            #if UNITY_VERSION >= 60000100
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #else
            #pragma multi_compile _ _FORWARD_PLUS
            #endif
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/ProbeVolumeVariants.hlsl"
            #pragma multi_compile_instancing
            #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap
            #pragma shader_feature_local_fragment _RELIEF
            #pragma multi_compile_fragment _ _ALPHATEST_ON
            #include "YmirTerrainUrp.hlsl"
            ENDHLSL
        }

    }

    SubShader
    {
        Tags { "Queue" = "Geometry-99" "IgnoreProjector" = "True" "RenderType" = "Opaque" "SplatCount" = "8" "TerrainCompatible" = "True" }
        CGPROGRAM
        // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
        #pragma use_dxc dx12 vulkan metal webgpu
        #pragma surface Surf Standard vertex:Vert finalcolor:Final finalgbuffer:FinalG decal:add noshadow fullforwardshadows nometa nolppv
        #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap forwardadd
        #pragma multi_compile_fog
        #pragma shader_feature_local_fragment _RELIEF
        #pragma multi_compile_local_fragment __ _ALPHATEST_ON
        #pragma target 4.5
        #include "UnityPBSLighting.cginc"
        #define YMIR_ADD 1
        #include "YmirTerrainBuiltIn.cginc"
        ENDCG
    }
}
