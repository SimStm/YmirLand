// Draws the map of the ground that YmirContact.hlsl reads, one terrain at a time: colour with smoothness, how much each layer covers, and height, seen from straight above.
// The ground looks as Ymir/Terrain shows it. The properties below are for terrains with another material: the plain layers, mixed as they are painted.
Shader "Hidden/YmirLand/Ground"
{
    Properties
    {
        _HeightBlend ("", Float) = 0
        _HeightBand ("", Float) = .3
        _SideFrom ("", Float) = 2
        _SideBand ("", Float) = .02
        _SideTurn ("", Float) = 0
        _Cells ("", Float) = 1.1
        _Seam ("", Float) = .22
        _Ragged ("", Float) = 1
        _Resize ("", Float) = 0
        _TurnA ("", Vector) = (-1,-1,-1,-1)
        _TurnB ("", Vector) = (-1,-1,-1,-1)
        _SideA ("", Vector) = (0,0,0,0)
        _SideB ("", Vector) = (0,0,0,0)
        _Picture ("", 2D) = "grey" {}
        _PictureFar ("", Float) = 0
        _PictureNear ("", Float) = 0
        _PictureFrom ("", Float) = 100
        _PictureTo ("", Float) = 1200
        _PictureArea ("", Vector) = (0,0,1,1)
        _Control0 ("", 2D) = "red" {}
        _Control1 ("", 2D) = "black" {}
        _Splat0 ("", 2D) = "grey" {}
        _Splat1 ("", 2D) = "grey" {}
        _Splat2 ("", 2D) = "grey" {}
        _Splat3 ("", 2D) = "grey" {}
        _Splat4 ("", 2D) = "grey" {}
        _Splat5 ("", 2D) = "grey" {}
        _Splat6 ("", 2D) = "grey" {}
        _Splat7 ("", 2D) = "grey" {}
        _Normal0 ("", 2D) = "bump" {}
        _Normal1 ("", 2D) = "bump" {}
        _Normal2 ("", 2D) = "bump" {}
        _Normal3 ("", 2D) = "bump" {}
        _Normal4 ("", 2D) = "bump" {}
        _Normal5 ("", 2D) = "bump" {}
        _Normal6 ("", 2D) = "bump" {}
        _Normal7 ("", 2D) = "bump" {}
        _Mask0 ("", 2D) = "grey" {}
        _Mask1 ("", 2D) = "grey" {}
        _Mask2 ("", 2D) = "grey" {}
        _Mask3 ("", 2D) = "grey" {}
        _Mask4 ("", 2D) = "grey" {}
        _Mask5 ("", 2D) = "grey" {}
        _Mask6 ("", 2D) = "grey" {}
        _Mask7 ("", 2D) = "grey" {}
    }
    SubShader
    {
        Pass
        {
            Name "Ground"
            ZTest Always ZWrite Off Cull Off
            HLSLPROGRAM
            // DXC where Unity supports it (faster compiles); FXC stays on DX11, OpenGL and WebGL.
            #pragma use_dxc dx12 vulkan metal webgpu
            #pragma target 4.5
            #pragma vertex Vert
            #pragma fragment Frag
            #include "UnityCG.cginc"
            float4 _TurnA, _TurnB, _SideA, _SideB, _ReliefA, _ReliefB, _PictureArea; float _PictureFar, _PictureNear, _PictureFrom, _PictureTo, _HeightBlend, _HeightBand, _SideFrom, _SideBand, _SideTurn, _Cells, _Seam, _Ragged, _Resize, _ReliefFar, _ReliefStep, _ReliefMost;
            float3 _GroundEye, _GroundSize, _GroundAt; float4 _GroundArea; // Where the camera is; size and corner of the terrain; the square to draw.
            float4 _GroundSlotA, _GroundSlotB; // The place of each layer of this terrain among the eight that meshes can read, or -1.
            Texture2D _GroundHeights; float4 _GroundHeights_TexelSize; SamplerState ground_linear_clamp_sampler;
            #define _WorldSpaceCameraPos _GroundEye
            #define YMIR_NORMAL(texel, scale) UnpackNormalWithScale(texel, scale)
            #define YMIR_TERRAIN_HDRP // A terrain with more than eight layers: what only the others cover takes the first one, not black.
            #include "YmirTerrainCore.hlsl"
            struct Varyings { float4 position : SV_POSITION; float2 place : TEXCOORD0; };
            Varyings Vert(uint i : SV_VertexID)
            {
                Varyings o; float2 c = float2(i == 1 || i == 2 || i == 4, i == 2 || i == 4 || i == 5), p = ((_GroundAt.xz + c * _GroundSize.xz - _GroundArea.xy) * _GroundArea.z) * 2 - 1;
                #if UNITY_UV_STARTS_AT_TOP
                p.y = -p.y;
                #endif
                o.position = float4(p, .5, 1); o.place = c; return o;
            }
            float Height(float2 place) { return UnpackHeightmap(_GroundHeights.SampleLevel(ground_linear_clamp_sampler, (place * (_GroundHeights_TexelSize.zw - 1) + .5) * _GroundHeights_TexelSize.xy, 0)) * _GroundSize.y * 65535 / 32766; }
            struct Out { float4 color : SV_Target0, low : SV_Target1, high : SV_Target2; float height : SV_Target3; };
            Out Frag(Varyings i)
            {
                float2 one = 1 / (_GroundHeights_TexelSize.zw - 1); float3 ground = float3(i.place.x * _GroundSize.x, Height(i.place), i.place.y * _GroundSize.z);
                float3 up = normalize(float3((Height(i.place - float2(one.x, 0)) - Height(i.place + float2(one.x, 0))) / (2 * one.x * _GroundSize.x), 1, (Height(i.place - float2(0, one.y)) - Height(i.place + float2(0, one.y))) / (2 * one.y * _GroundSize.z)));
                YmirLook l = YmirSample(i.place, ground, up, _GroundEye - ground - _GroundAt); Out o; o.color = float4(l.albedo, l.smoothness); o.height = ground.y + _GroundAt.y; o.low = o.high = 0;
                float2 at = (i.place * (_Control0_TexelSize.zw - 1) + .5) * _Control0_TexelSize.xy; float4 wa = _Control0.SampleLevel(sampler_Control0, at, 0), wb = _Control1.SampleLevel(sampler_Control0, at, 0);
                [loop] for (int n = 0; n < 8; n++) { float w = n < 4 ? wa[n & 3] : wb[n & 3], slot = n < 4 ? _GroundSlotA[n & 3] : _GroundSlotB[n & 3]; o.low += w * (slot == float4(0, 1, 2, 3)); o.high += w * (slot == float4(4, 5, 6, 7)); }
                return o;
            }
            ENDHLSL
        }
    }
}
