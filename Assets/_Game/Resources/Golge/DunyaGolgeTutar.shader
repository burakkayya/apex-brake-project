// Garaj zemini: fotoğrafın üstüne yalnız arabanın gölgesini ve altındaki temas karartısını düşürür.
Shader "ApexBrake/Dunya/GolgeTutar"
{
    SubShader
    {
        Tags { "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-20" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off Blend DstColor Zero
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #include "DunyaOrtak.hlsl"
            float4 _Golge;   // gölgede kalan renk payı (gök ışığı / toplam ışık)
            struct A { float4 p : SV_POSITION; float3 w : TEXCOORD0; float3 o : TEXCOORD1; };
            A V(DnGiris i) { A o; o.w = TransformObjectToWorld(i.k.xyz); o.p = TransformWorldToHClip(o.w); o.o = i.k.xyz; return o; }
            half4 F(A i) : SV_Target
            {
                half k = DnSs(11.0h, 7.0h, length(i.o.xz)), g = lerp(1.0h, DnGolgeAl(i.w), k);
                half2 q = max(abs(i.o.xz) - half2(.62h, 1.75h), 0.0h); half t = exp(-dot(q, q) * 5.0h);
                return half4(lerp(_Golge.rgb, 1.0h, g) * (1.0h - 0.62h * t), 1.0h);
            }
            ENDHLSL
        }
    }
}
