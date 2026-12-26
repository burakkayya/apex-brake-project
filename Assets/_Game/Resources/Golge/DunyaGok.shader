Shader "ApexBrake/Dunya/Gok"
{
    SubShader
    {
        Tags { "RenderType" = "Background" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry+480" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #include "DunyaOrtak.hlsl"
            float4 _DnSimsek;   // güç, yön
            struct A { float4 p : SV_POSITION; float3 d : TEXCOORD0; };
            A V(DnGiris i) { A o; o.d = i.k.xyz; o.p = TransformWorldToHClip(_WorldSpaceCameraPos + i.k.xyz * 500.0);
                #if UNITY_REVERSED_Z
                    o.p.z = o.p.w * 1e-6;
                #else
                    o.p.z = o.p.w * 0.999999;
                #endif
                return o; }
            half4 F(A i) : SV_Target
            {
                float3 d = normalize(i.d); float2 u = DnGokUV(float3(d.x, max(d.y, 0.0004), d.z)); float3 k = SAMPLE_TEXTURE2D_LOD(_DnGok, sampler_DnGok, u, 0).rgb;
                float a = atan2(d.x, d.z) - _DnSimsek.y; a = atan2(sin(a), cos(a)); k += _DnSimsek.x * float3(.75, .9, 1.25) * exp(-a * a * 14.) * exp(-max(d.y, 0.) * 6.) * (.3 + k * 2.);
                half g = saturate(dot(d, _DnGunes.xyz)); g *= g; g *= g; half gun = 0.10h * g * g + 0.24h * DnSs(0.91h, 0.995h, dot(d, _DnGunes.xyz));   // güneşin çevresi ışır
                return half4(DnTon(k, i.p), DnIsima(gun + 0.5h * saturate(_DnSimsek.x), 0.0h));
            }
            ENDHLSL
        }
    }
}
