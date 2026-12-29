// Terrain layers without a visible repeat, seen from the side on steep ground, and mixed by their heights. Up to eight layers in one pass.
Shader "Ymir/Terrain"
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
        _TurnA ("Turn, Layers 1 to 4 (-1 Repeats as It Is)", Vector) = (1,1,1,1)
        _TurnB ("Turn, Layers 5 to 8 (-1 Repeats as It Is)", Vector) = (1,1,1,1)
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
        [HideInInspector] _Control0 ("Control 0", 2D) = "red" {}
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

    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.high-definition": "17.0" }
        // HDRP draws at most eight layers.
        Tags { "RenderPipeline" = "HDRenderPipeline" "RenderType" = "Opaque" "SplatCount" = "8" "TerrainCompatible" = "True" }

        Pass
        {
            Name "GBuffer"
            Tags { "LightMode" = "GBuffer" }
            Stencil { WriteMask 14 Ref 10 Comp Always Pass Replace }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma target 4.5
            #pragma only_renderers d3d11 playstation xboxone xboxseries vulkan metal switch switch2
            #pragma multi_compile_instancing
            #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap
            #pragma shader_feature_local_fragment _RELIEF
            #pragma multi_compile_fragment _ _ALPHATEST_ON
            #pragma multi_compile _ DEBUG_DISPLAY
            #pragma multi_compile _ LIGHTMAP_ON
            #pragma multi_compile _ DIRLIGHTMAP_COMBINED
            #pragma multi_compile _ DYNAMICLIGHTMAP_ON
            #pragma multi_compile_fragment _ SHADOWS_SHADOWMASK
            #pragma multi_compile_fragment _ PROBE_VOLUMES_L1 PROBE_VOLUMES_L2
            #pragma multi_compile_fragment DECALS_OFF DECALS_3RT DECALS_4RT
            #pragma multi_compile_fragment _ DECAL_SURFACE_GRADIENT
            #pragma multi_compile_fragment _ RENDERING_LAYERS
            #define SHADERPASS SHADERPASS_GBUFFER
            #include "YmirTerrainHdrp.hlsl"
            ENDHLSL
        }

        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "Forward" }
            Stencil { WriteMask 6 Ref 0 Comp Always Pass Replace }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma target 4.5
            #pragma only_renderers d3d11 playstation xboxone xboxseries vulkan metal switch switch2
            #pragma multi_compile_instancing
            #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap
            #pragma shader_feature_local_fragment _RELIEF
            #pragma multi_compile_fragment _ _ALPHATEST_ON
            #pragma multi_compile _ DEBUG_DISPLAY
            #pragma multi_compile _ LIGHTMAP_ON
            #pragma multi_compile _ DIRLIGHTMAP_COMBINED
            #pragma multi_compile _ DYNAMICLIGHTMAP_ON
            #pragma multi_compile_fragment _ SHADOWS_SHADOWMASK
            #pragma multi_compile_fragment _ PROBE_VOLUMES_L1 PROBE_VOLUMES_L2
            #pragma multi_compile_fragment DECALS_OFF DECALS_3RT DECALS_4RT
            #pragma multi_compile_fragment _ DECAL_SURFACE_GRADIENT
            #pragma multi_compile_fragment PUNCTUAL_SHADOW_LOW PUNCTUAL_SHADOW_MEDIUM PUNCTUAL_SHADOW_HIGH
            #pragma multi_compile_fragment DIRECTIONAL_SHADOW_LOW DIRECTIONAL_SHADOW_MEDIUM DIRECTIONAL_SHADOW_HIGH
            #pragma multi_compile_fragment AREA_SHADOW_MEDIUM AREA_SHADOW_HIGH
            #pragma multi_compile_fragment SCREEN_SPACE_SHADOWS_OFF SCREEN_SPACE_SHADOWS_ON
            #pragma multi_compile_fragment _ CONTACT_SHADOWS_OFF
            #pragma multi_compile_fragment USE_FPTL_LIGHTLIST USE_CLUSTERED_LIGHTLIST
            #define SHADERPASS SHADERPASS_FORWARD
            #include "YmirTerrainHdrp.hlsl"
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ZClip [_ZClip]
            ColorMask 0
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma target 4.5
            #pragma only_renderers d3d11 playstation xboxone xboxseries vulkan metal switch switch2
            #pragma multi_compile_instancing
            #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap
            #pragma multi_compile_fragment _ _ALPHATEST_ON
            #define SHADERPASS SHADERPASS_SHADOWS
            #include "YmirTerrainHdrp.hlsl"
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            Stencil { WriteMask 8 Ref 8 Comp Always Pass Replace }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma target 4.5
            #pragma only_renderers d3d11 playstation xboxone xboxseries vulkan metal switch switch2
            #pragma multi_compile_instancing
            #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap
            #pragma multi_compile_fragment _ _ALPHATEST_ON
            #pragma multi_compile _ WRITE_NORMAL_BUFFER
            #pragma multi_compile_fragment _ WRITE_MSAA_DEPTH
            #pragma multi_compile _ WRITE_DECAL_BUFFER WRITE_RENDERING_LAYER
            #define SHADERPASS SHADERPASS_DEPTH_ONLY
            #include "YmirTerrainHdrp.hlsl"
            ENDHLSL
        }

        Pass
        {
            Name "SceneSelectionPass"
            Tags { "LightMode" = "SceneSelectionPass" }
            Cull Off
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma target 4.5
            #pragma only_renderers d3d11 playstation xboxone xboxseries vulkan metal switch switch2
            #pragma multi_compile_instancing
            #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap
            #pragma multi_compile_fragment _ _ALPHATEST_ON
            #pragma editor_sync_compilation
            #define SHADERPASS SHADERPASS_DEPTH_ONLY
            #define SCENESELECTIONPASS
            #include "YmirTerrainHdrp.hlsl"
            ENDHLSL
        }

        UsePass "Hidden/Nature/Terrain/Utilities/PICKING"
    }

    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "Queue" = "Geometry-100" "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "UniversalMaterialType" = "Lit" "TerrainCompatible" = "True" "SplatCount" = "8" }

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #define YMIR_LIT 1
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
            Tags { "LightMode" = "UniversalGBuffer" }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #define YMIR_LIT 1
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

        // The relief of the terrain alone: ambient occlusion needs no pebbles.
        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap
            #pragma multi_compile_fragment _ _ALPHATEST_ON
            #include "YmirTerrainUrp.hlsl"
            struct Varyings { float4 position : SV_POSITION; float2 place : TEXCOORD0; float3 normal : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            Varyings Vert(Attributes v) { Varyings o = (Varyings)0; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); YmirPatch(v); o.position = TransformObjectToHClip(v.position.xyz); o.place = v.uv; o.normal = v.normal; return o; }
            half4 Frag(Varyings i) : SV_Target { YmirHole(i.place); return half4(YmirUp(i.place, i.normal), 0); }
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ColorMask 0
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap
            #pragma multi_compile_fragment _ _ALPHATEST_ON
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "YmirTerrainUrp.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection, _LightPosition;
            struct Varyings { float4 position : SV_POSITION; float2 place : TEXCOORD0; };
            Varyings Vert(Attributes v)
            {
                Varyings o = (Varyings)0; UNITY_SETUP_INSTANCE_ID(v); YmirPatch(v); float3 at = TransformObjectToWorld(v.position.xyz), up = TransformObjectToWorldNormal(v.normal);
            #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 to = normalize(_LightPosition - at);
            #else
                float3 to = _LightDirection;
            #endif
                o.position = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(at, up, to))); o.place = v.uv; return o;
            }
            half4 Frag(Varyings i) : SV_Target { YmirHole(i.place); return 0; }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ColorMask R
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap
            #pragma multi_compile_fragment _ _ALPHATEST_ON
            #include "YmirTerrainUrp.hlsl"
            struct Varyings { float4 position : SV_POSITION; float2 place : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            Varyings Vert(Attributes v) { Varyings o = (Varyings)0; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); YmirPatch(v); o.position = TransformObjectToHClip(v.position.xyz); o.place = v.uv; return o; }
            half4 Frag(Varyings i) : SV_Target { YmirHole(i.place); return i.position.z; }
            ENDHLSL
        }

        Pass
        {
            Name "SceneSelectionPass"
            Tags { "LightMode" = "SceneSelectionPass" }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap
            #pragma multi_compile_fragment _ _ALPHATEST_ON
            #include "YmirTerrainUrp.hlsl"
            int _ObjectId, _PassValue;
            struct Varyings { float4 position : SV_POSITION; float2 place : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            Varyings Vert(Attributes v) { Varyings o = (Varyings)0; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); YmirPatch(v); o.position = TransformObjectToHClip(v.position.xyz); o.place = v.uv; return o; }
            half4 Frag(Varyings i) : SV_Target { YmirHole(i.place); return half4(_ObjectId, _PassValue, 1, 1); }
            ENDHLSL
        }

        UsePass "Hidden/Nature/Terrain/Utilities/PICKING"
    }

    SubShader
    {
        Tags { "Queue" = "Geometry-100" "RenderType" = "Opaque" "SplatCount" = "8" "TerrainCompatible" = "True" }
        CGPROGRAM
        // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
        #pragma use_dxc dx12 vulkan metal webgpu
        #pragma surface Surf Standard vertex:Vert finalcolor:Final finalgbuffer:FinalG addshadow fullforwardshadows nometa nolppv
        #pragma instancing_options assumeuniformscaling nomatrices nolightprobe nolightmap forwardadd
        #pragma multi_compile_fog
        #pragma shader_feature_local_fragment _RELIEF
        #pragma multi_compile_local_fragment __ _ALPHATEST_ON
        #pragma target 4.5
        #include "UnityPBSLighting.cginc"
        #include "YmirTerrainBuiltIn.cginc"
        ENDCG
        UsePass "Hidden/Nature/Terrain/Utilities/PICKING"
        UsePass "Hidden/Nature/Terrain/Utilities/SELECTION"
    }
    // Layers 9 and up, and the ground beyond the Base Map Distance. Never a shader of a pipeline: a build would take all of it along, also where that pipeline is not used.
    Dependency "AddPassShader" = "Hidden/Ymir/Terrain (Add Pass)"
    Dependency "BaseMapShader" = "Hidden/Ymir/Terrain (Base Map)"
    Dependency "BaseMapGenShader" = "Hidden/Ymir/Terrain (Base Map Gen)"
}
