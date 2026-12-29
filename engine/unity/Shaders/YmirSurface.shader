// A PBR surface for walls, paving and ground: hides the repeat of its textures and shows their relief. Works on any mesh with uv, and needs no tangents.
// The same effects are there as sub graphs for Shader Graph.
Shader "Ymir/Surface"
{
    Properties
    {
        [MainColor] _BaseColor ("Colour", Color) = (1,1,1,1)
        [MainTexture] _BaseMap ("Texture", 2D) = "white" {}
        [NoScaleOffset][Normal] _BumpMap ("Normal", 2D) = "bump" {}
        _BumpScale ("Normal Strength", Range(0, 2)) = 1
        [Tooltip(R metallic, G occlusion, A smoothness)] [Toggle(_MASKMAP)] _UseMask ("Use a Mask", Float) = 0
        [NoScaleOffset] _MaskMap ("Mask", 2D) = "white" {}
        _Metallic ("Metallic", Range(0, 1)) = 0
        _Smoothness ("Smoothness", Range(0, 1)) = .3
        _Occlusion ("Occlusion Strength", Range(0, 1)) = 1
        [NoScaleOffset] _HeightMap ("Height", 2D) = "gray" {}

        [Header(Hide the Repeat)]
        [KeywordEnum(None, Cells, Blend, Pieces)] _Tile ("Method", Float) = 0
        _Cells ("Cells per Tile", Range(.3, 6)) = 1.2
        _Seam ("Seam Width", Range(.005, .5)) = .3
        _Ragged ("Seam Raggedness", Range(0, 2)) = 1
        [Tooltip(Only with Blend and a height map)] _FollowHeight ("Seam Follows Height", Range(0, 1)) = 1
        _Turn ("Turn", Range(0, 1)) = 1
        [Toggle] _Mirror ("Mirror", Float) = 1
        _Resize ("Change of Size", Range(0, .4)) = .1
        _Pieces ("Pieces (Across, Up, Row Shift, First Row)", Vector) = (4,4,.5,0)

        [Header(Relief)]
        [Toggle(_RELIEF)] _UseRelief ("Show Relief", Float) = 0
        _Relief ("Depth in Meters", Range(0, .3)) = .03
        _ReliefStep ("Texels per Step (Low Is Finer)", Range(1, 8)) = 3
        _ReliefMost ("Most Steps", Range(4, 64)) = 24
        _ReliefPixels ("Smallest Relief in Pixels", Range(.5, 8)) = 1

        [Header(On a Terrain)]
        [Tooltip(Needs a Ymir Ground in the scene)] [Toggle(_GROUND_CONTACT)] _UseContact ("Blend with the Ground", Float) = 0
        _ContactWidth ("How Far It Climbs in Meters", Range(.02, 2)) = .3
        _ContactRagged ("Unevenness", Range(0, 1)) = .7
    }

    // High Definition pipeline. No HLSLINCLUDE in this file: it reaches every sub shader, and the packages of one pipeline are missing in the other.
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.high-definition": "17.0" }
        // The queue of surfaces that receive decals.
        Tags { "RenderPipeline" = "HDRenderPipeline" "RenderType" = "Opaque" "Queue" = "Geometry+225" }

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
            #pragma shader_feature_local_fragment _ _TILE_CELLS _TILE_BLEND _TILE_PIECES
            #pragma shader_feature_local_fragment _RELIEF
            #pragma shader_feature_local_fragment _MASKMAP
            #pragma shader_feature_local_fragment _GROUND_CONTACT
            #pragma target 4.5
            #pragma only_renderers d3d11 playstation xboxone xboxseries vulkan metal switch switch2
            #pragma multi_compile_instancing
            #pragma instancing_options renderinglayer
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
            #include "YmirSurfaceHdrp.hlsl"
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
            #pragma shader_feature_local_fragment _ _TILE_CELLS _TILE_BLEND _TILE_PIECES
            #pragma shader_feature_local_fragment _RELIEF
            #pragma shader_feature_local_fragment _MASKMAP
            #pragma shader_feature_local_fragment _GROUND_CONTACT
            #pragma target 4.5
            #pragma only_renderers d3d11 playstation xboxone xboxseries vulkan metal switch switch2
            #pragma multi_compile_instancing
            #pragma instancing_options renderinglayer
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
            #include "YmirSurfaceHdrp.hlsl"
            ENDHLSL
        }

        // What baked light bounces off.
        Pass
        {
            Name "META"
            Tags { "LightMode" = "META" }
            Cull Off
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma target 4.5
            #pragma only_renderers d3d11 playstation xboxone xboxseries vulkan metal switch switch2
            #pragma shader_feature EDITOR_VISUALIZATION
            #define SHADERPASS SHADERPASS_LIGHT_TRANSPORT
            #include "YmirSurfaceHdrp.hlsl"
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
            #pragma instancing_options renderinglayer
            #define SHADERPASS SHADERPASS_SHADOWS
            #include "YmirSurfaceHdrp.hlsl"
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
            #pragma shader_feature_local_fragment _ _TILE_CELLS _TILE_BLEND _TILE_PIECES
            #pragma shader_feature_local_fragment _RELIEF
            #pragma shader_feature_local_fragment _MASKMAP
            #pragma shader_feature_local_fragment _GROUND_CONTACT
            #pragma target 4.5
            #pragma only_renderers d3d11 playstation xboxone xboxseries vulkan metal switch switch2
            #pragma multi_compile_instancing
            #pragma instancing_options renderinglayer
            #pragma multi_compile _ WRITE_NORMAL_BUFFER
            #pragma multi_compile_fragment _ WRITE_MSAA_DEPTH
            #pragma multi_compile _ WRITE_DECAL_BUFFER WRITE_RENDERING_LAYER
            #define SHADERPASS SHADERPASS_DEPTH_ONLY
            #include "YmirSurfaceHdrp.hlsl"
            ENDHLSL
        }

        Pass
        {
            Name "MotionVectors"
            Tags { "LightMode" = "MotionVectors" }
            Stencil { WriteMask 40 Ref 40 Comp Always Pass Replace }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma shader_feature_local_fragment _ _TILE_CELLS _TILE_BLEND _TILE_PIECES
            #pragma shader_feature_local_fragment _RELIEF
            #pragma shader_feature_local_fragment _MASKMAP
            #pragma shader_feature_local_fragment _GROUND_CONTACT
            #pragma target 4.5
            #pragma only_renderers d3d11 playstation xboxone xboxseries vulkan metal switch switch2
            #pragma multi_compile_instancing
            #pragma instancing_options renderinglayer
            #pragma multi_compile _ WRITE_NORMAL_BUFFER
            #pragma multi_compile_fragment _ WRITE_MSAA_DEPTH
            #pragma multi_compile _ WRITE_DECAL_BUFFER_AND_RENDERING_LAYER
            #define SHADERPASS SHADERPASS_MOTION_VECTORS
            #include "YmirSurfaceHdrp.hlsl"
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
            #pragma instancing_options renderinglayer
            #pragma editor_sync_compilation
            #define SHADERPASS SHADERPASS_DEPTH_ONLY
            #define SCENESELECTIONPASS
            #include "YmirSurfaceHdrp.hlsl"
            ENDHLSL
        }

        Pass
        {
            Name "ScenePickingPass"
            Tags { "LightMode" = "Picking" }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma target 4.5
            #pragma only_renderers d3d11 playstation xboxone xboxseries vulkan metal switch switch2
            #pragma multi_compile_instancing
            #pragma instancing_options renderinglayer
            #pragma editor_sync_compilation
            #define SHADERPASS SHADERPASS_DEPTH_ONLY
            #define SCENEPICKINGPASS
            #include "YmirSurfaceHdrp.hlsl"
            ENDHLSL
        }
    }

    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Opaque" "UniversalMaterialType" = "Lit" "Queue" = "Geometry" }

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "YmirSurfaceProperties.hlsl"
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma shader_feature_local_fragment _ _TILE_CELLS _TILE_BLEND _TILE_PIECES
            #pragma shader_feature_local_fragment _RELIEF
            #pragma shader_feature_local_fragment _MASKMAP
            #pragma shader_feature_local_fragment _GROUND_CONTACT
            #pragma target 3.5
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fragment _ _DBUFFER_MRT1 _DBUFFER_MRT2 _DBUFFER_MRT3
            // Unity 6.0 calls this keyword _FORWARD_PLUS.
            #if UNITY_VERSION >= 60000100
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #else
            #pragma multi_compile _ _FORWARD_PLUS
            #endif
            #pragma multi_compile _ LIGHTMAP_SHADOW_MIXING
            #pragma multi_compile _ SHADOWS_SHADOWMASK
            #pragma multi_compile _ DIRLIGHTMAP_COMBINED
            #pragma multi_compile _ LIGHTMAP_ON
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "YmirSurfaceUrp.hlsl"
            ENDHLSL
        }

        // Deferred rendering paths. Decals of the user reach the surface here too.
        Pass
        {
            Name "GBuffer"
            Tags { "LightMode" = "UniversalGBuffer" }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #define YMIR_GBUFFER 1
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "YmirSurfaceProperties.hlsl"
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma shader_feature_local_fragment _ _TILE_CELLS _TILE_BLEND _TILE_PIECES
            #pragma shader_feature_local_fragment _RELIEF
            #pragma shader_feature_local_fragment _MASKMAP
            #pragma shader_feature_local_fragment _GROUND_CONTACT
            #pragma target 4.5
            #pragma exclude_renderers gles3 glcore
            #pragma multi_compile_fragment _ _DBUFFER_MRT1 _DBUFFER_MRT2 _DBUFFER_MRT3
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ LIGHTMAP_SHADOW_MIXING
            #pragma multi_compile _ SHADOWS_SHADOWMASK
            #pragma multi_compile _ DIRLIGHTMAP_COMBINED
            #pragma multi_compile _ LIGHTMAP_ON
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT
            #pragma multi_compile_fragment _ _RENDER_PASS_ENABLED
            #if UNITY_VERSION >= 60000100
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #endif
            #pragma multi_compile_instancing
            #pragma instancing_options renderinglayer
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/RenderingLayers.hlsl"
            #include "YmirSurfaceUrp.hlsl"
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
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "YmirSurfaceProperties.hlsl"
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection, _LightPosition;
            struct Attributes { float4 position : POSITION; float3 normal : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            float4 Vert(Attributes v) : SV_POSITION
            {
                UNITY_SETUP_INSTANCE_ID(v);
                float3 world = TransformObjectToWorld(v.position.xyz), normal = TransformObjectToWorldNormal(v.normal);
            #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 direction = normalize(_LightPosition - world);
            #else
                float3 direction = _LightDirection;
            #endif
                return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(world, normal, direction)));
            }
            half4 Frag(float4 p : SV_POSITION) : SV_Target { return 0; }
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
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "YmirSurfaceProperties.hlsl"
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            struct Attributes { float4 position : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            float4 Vert(Attributes v) : SV_POSITION { UNITY_SETUP_INSTANCE_ID(v); return TransformObjectToHClip(v.position.xyz); }
            half Frag(float4 p : SV_POSITION) : SV_Target { return p.z; }
            ENDHLSL
        }

        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "YmirSurfaceProperties.hlsl"
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            struct Attributes { float4 position : POSITION; float3 normal : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 position : SV_POSITION; float3 normal : TEXCOORD0; };
            Varyings Vert(Attributes v) { Varyings o; UNITY_SETUP_INSTANCE_ID(v); o.position = TransformObjectToHClip(v.position.xyz); o.normal = TransformObjectToWorldNormal(v.normal); return o; }
            half4 Frag(Varyings i) : SV_Target { return half4(NormalizeNormalPerPixel(i.normal), 0); }
            ENDHLSL
        }

        // What baked light bounces off.
        Pass
        {
            Name "Meta"
            Tags { "LightMode" = "Meta" }
            Cull Off
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "YmirSurfaceProperties.hlsl"
            #pragma vertex UniversalVertexMeta
            #pragma fragment Frag
            #pragma shader_feature EDITOR_VISUALIZATION
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/UniversalMetaPass.hlsl"
            Texture2D _BaseMap; SamplerState sampler_BaseMap;
            half4 Frag(Varyings i) : SV_Target { MetaInput m = (MetaInput)0; m.Albedo = _BaseMap.Sample(sampler_BaseMap, i.uv).rgb * _BaseColor.rgb; return UniversalFragmentMeta(i, m); }
            ENDHLSL
        }
    }

    // Built-in pipeline.
    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" }

        // Unity's own pass moves the surface inwards by more than a post is thick, which shows as a ghost beside it.
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            CGPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_shadowcaster
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct Varyings { V2F_SHADOW_CASTER; UNITY_VERTEX_OUTPUT_STEREO };
            Varyings Vert(appdata_base v) { Varyings o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); TRANSFER_SHADOW_CASTER(o) return o; }
            float4 Frag(Varyings i) : SV_Target { SHADOW_CASTER_FRAGMENT(i) }
            ENDCG
        }

        CGPROGRAM
        // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
        #pragma use_dxc dx12 vulkan metal webgpu
        #pragma surface Surf Standard fullforwardshadows vertex:Vert
        #pragma target 4.0
        #pragma shader_feature_local_fragment _ _TILE_CELLS _TILE_BLEND _TILE_PIECES
        #pragma shader_feature_local_fragment _RELIEF
        #pragma shader_feature_local_fragment _MASKMAP
        #pragma shader_feature_local_fragment _GROUND_CONTACT
        float4 _BaseMap_ST, _HeightMap_TexelSize, _Pieces;
        half4 _BaseColor;
        float _BumpScale, _Metallic, _Occlusion, _Smoothness, _Cells, _Seam, _Ragged, _FollowHeight, _Turn, _Mirror, _Resize, _Relief, _ReliefStep, _ReliefMost, _ReliefPixels, _ContactWidth, _ContactRagged;
        // Unity first reads the shader with an old compiler that only wants to know what goes in and out.
        #ifdef SHADER_TARGET_SURFACE_ANALYSIS
        struct YmirSurfaceLook { float3 albedo, normal; float metallic, smoothness, occlusion; };
        YmirSurfaceLook YmirSurfaceSample(float3 from, float3 up, float3 eye, float2 uv, float2 pixel) { YmirSurfaceLook o; o.albedo = from + eye; o.normal = up + pixel.xyy; o.metallic = uv.x; o.smoothness = uv.y; o.occlusion = pixel.x; return o; }
        #else
        Texture2D _BaseMap, _BumpMap, _MaskMap, _HeightMap; SamplerState sampler_BaseMap, sampler_BumpMap, sampler_MaskMap, sampler_HeightMap;
        #define YMIR_NORMAL(texel, scale) UnpackScaleNormal(texel, scale)
        #include "YmirSurfaceCore.hlsl"
        #endif
        struct Input { float3 from; float2 plan; float4 screenPos; float3 worldNormal; INTERNAL_DATA };
        void Vert(inout appdata_full v, out Input o)
        {
            UNITY_INITIALIZE_OUTPUT(Input, o); o.plan = v.texcoord.xy; o.from = mul(unity_ObjectToWorld, v.vertex).xyz - _WorldSpaceCameraPos;
            // Unity wants the normal in the axes of the mesh. Any axes do, because the ones of the texture come from its derivatives.
            v.normal = normalize(v.normal); float3 side = abs(v.normal.y) < .9 ? float3(0, 1, 0) : float3(1, 0, 0); v.tangent = float4(normalize(cross(v.normal, side)), -1); // Dynamic batching hands over normals that are not one long.
        }
        void Surf(Input i, inout SurfaceOutputStandard o)
        {
            float3 x = WorldNormalVector(i, float3(1, 0, 0)), y = WorldNormalVector(i, float3(0, 1, 0)), up = WorldNormalVector(i, float3(0, 0, 1));
            YmirSurfaceLook look = YmirSurfaceSample(i.from, up, -i.from / max(length(i.from), 1e-5), i.plan, i.screenPos.xy / max(i.screenPos.w, .0001) * _ScreenParams.xy);
            o.Albedo = look.albedo; o.Metallic = look.metallic; o.Smoothness = look.smoothness; o.Occlusion = look.occlusion;
            o.Normal = float3(dot(look.normal, x), dot(look.normal, y), dot(look.normal, up));
        }
        ENDCG
    }
    Fallback "Diffuse"
}
