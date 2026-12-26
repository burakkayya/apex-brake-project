// Lastik dumanı ve toz: kameraya dönük yumuşak öbek; gök ve güneşle aydınlanır, bölümün toz rengini alır, sise karışır.
Shader "ApexBrake/Dunya/Duman"
{
    SubShader
    {
        Tags { "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-5" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #include "DunyaOrtak.hlsl"
            float4 _DnToz;
            struct G { float4 k : POSITION; half4 c : COLOR; float2 u : TEXCOORD0; };
            struct A { float4 p : SV_POSITION; half4 c : COLOR; float2 u : TEXCOORD0; half4 sis : TEXCOORD1; float3 w : TEXCOORD2; half y : TEXCOORD3; };
            A V(G i) { A o; float3 w = TransformObjectToWorld(i.k.xyz); o.p = TransformWorldToHClip(w);
                float4 q = TransformWorldToHClip(w + normalize(_WorldSpaceCameraPos - w) * 1.3); o.p.z = q.z / q.w * o.p.w;   // yola batan yarısı kesilmesin
                o.w = w; o.c = i.c; o.u = i.u * 2.0 - 1.0; float d = -TransformWorldToView(w).z; o.sis = DnSisHesap(d); o.y = saturate((d - 2.6) / 4.0); return o; }   // kameraya değen öbek silinir
            half4 F(A i) : SV_Target
            {
                half g = DnGurultu(i.w.xz * 5.0 + i.w.y * 4.0) * .65h + DnGurultu(i.w.zx * 11.0 + i.w.y * 9.0) * .35h, r = length(i.u) * (.80h + .55h * g), a = 1.0h - DnSs(.10h, .80h, r);
                half3 n = normalize(half3(i.u.x * .4h, i.u.y * .8h + .5h, 0.2h));
                half3 k = _DnToz.rgb * (DnOrtam(half3(0, 1, 0), 1.0h) * (.55h + .45h * n.y) + _DnGunesRenk.rgb * (.10h + .22h * saturate(n.y)));
                return half4(DnTon(lerp(k, i.sis.rgb, i.sis.a), i.p), a * i.c.a * i.y);
            }
            ENDHLSL
        }
    }
}
