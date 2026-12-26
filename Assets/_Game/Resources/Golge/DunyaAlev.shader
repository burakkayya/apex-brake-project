// Egzoz alevi: enerji boşalırken uzun, vites değişiminde kısa. Koni -z yönünde uzar; renk.r = boy (0 uç … 1 kuyruk), renk.g = faz.
Shader "ApexBrake/Dunya/Alev"
{
    Properties { _Guc ("Guc, sicaklik", Vector) = (0,0,0,0) }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+4" "RenderPipeline" = "UniversalPipeline" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off Blend One OneMinusSrcAlpha, Zero OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #include "DunyaOrtak.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Guc;
            CBUFFER_END
            struct A { float4 p : SV_POSITION; float3 w : TEXCOORD0; half3 n : TEXCOORD1; half3 t : TEXCOORD2; };
            A V(DnGiris i)
            {
                A o; float t = i.c.r, z = _Time.y * 31.0 + i.c.g * 40.0, d = 0.72 + 0.28 * sin(z) * sin(z * 0.37 + 1.3) + 0.14 * sin(z * 2.3); float3 p = i.k.xyz, m = i.n.xyz; float boy = _Guc.x * d;
                p.z -= t * boy * 1.15; p.xy += float2(sin(z * 0.8 + t * 5.0), cos(z * 0.63 + t * 4.0)) * 0.05 * t * t * boy; o.w = TransformObjectToWorld(p); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(m); o.t = half3(t, saturate(_Guc.x * 3.0), _Guc.y); return o;
            }
            half4 F(A i) : SV_Target
            {
                half3 v = normalize(_WorldSpaceCameraPos - i.w); half k = abs(dot(normalize(i.n), v)); k *= k; half t = i.t.x, s = saturate(1.0h - t);
                half3 c = lerp(half3(0.55h, 1.0h, 2.6h), half3(2.8h, 1.15h, 0.22h), DnSs(0.05h, 0.35h, t)); c = lerp(c, half3(1.9h, 0.22h, 0.03h), DnSs(0.35h, 0.9h, t)); c = lerp(c, half3(3.0h, 1.55h, 0.35h), i.t.z * s * 0.4h);
                half g = k * s * i.t.y; return half4(c * g * 0.8h * _DnAyar.x, saturate(g * 1.5h) * 0.85h);   // arkasını biraz örter: açık renk zeminde de görünür
            }
            ENDHLSL
        }
    }
}
