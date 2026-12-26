// Işık almayan renk: neon şerit, mağara kubbesi (_Carp ile parlaklık); toplamalı hali ışık havuzu ve huzme.
Shader "ApexBrake/Dunya/Parlak"
{
    Properties { _Carp ("Parlaklik", Float) = 1 _Sisli ("Sis", Float) = 1 [Enum(UnityEngine.Rendering.BlendMode)] _Kay2 ("Kaynak", Float) = 1 [Enum(UnityEngine.Rendering.BlendMode)] _Hed ("Hedef", Float) = 0 _Yaz ("ZWrite", Float) = 1 _Kay ("Kaydirma", Float) = 0 _Renk ("Renk (a: kose rengi karisimi)", Vector) = (1,1,1,1) }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite [_Yaz] Blend [_Kay2] [_Hed] Offset [_Kay], [_Kay]
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #pragma multi_compile_local _ _TOPLAMALI
            #pragma multi_compile_local _ _KENAR   // şeridin iki kenarı yumuşar (ışık izi)
            #include "DunyaOrtak.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Renk; float _Carp, _Sisli, _Kay2, _Hed, _Yaz, _Kay;
            CBUFFER_END
            struct A { float4 p : SV_POSITION; half4 c : COLOR; half4 sis : TEXCOORD0; half en : TEXCOORD1; };
            A V(DnGiris i, float2 uv : TEXCOORD0) { A o; o.en = uv.y * 2.0 - 1.0; float3 w = TransformObjectToWorld(i.k.xyz); o.p = DnUzagaKoy(TransformWorldToHClip(w)); o.c = half4(lerp(1.0, DnLin(i.c.rgb), _Renk.a) * _Renk.rgb * _Carp, 1); o.sis = DnSisHesap(-TransformWorldToView(w).z); o.sis.a *= _Sisli; return o; }
            half4 F(A i) : SV_Target
            {
                #ifdef _KENAR
                    half kn = 1.0h - i.en * i.en; i.c.rgb *= kn * kn;
                #endif
                #ifdef _TOPLAMALI
                    return half4(i.c.rgb * (1.0h - i.sis.a) * _DnAyar.x, 0);
                #else
                    return half4(DnTon(lerp(i.c.rgb, i.sis.rgb, i.sis.a), i.p), DnIsima((max(i.c.r, max(i.c.g, i.c.b)) - 0.75h) * 0.7h, i.sis.a));
                #endif
            }
            ENDHLSL
        }
    }
}
