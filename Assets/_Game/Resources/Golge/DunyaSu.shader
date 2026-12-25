// Su: kıyıya uzaklıktan derinlik rengi, köşeli dalga, köpük, gök yansıması.
Shader "ApexBrake/Dunya/Su"
{
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry+20" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" } Cull Off
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "DunyaOrtak.hlsl"
            TEXTURE2D(_DnKiyi); SAMPLER(sampler_DnKiyi); float4 _DnKiyiYer;
            struct A { float4 p : SV_POSITION; float3 w : TEXCOORD0; };
            A V(DnGiris i)
            {
                A o; o.w = TransformObjectToWorld(i.k.xyz); float r = frac(sin(dot(floor(o.w.xz * 3.), float2(127.1, 311.7))) * 43758.5);
                o.w.y += .17 * sin(_Time.y * (.9 + .8 * r) + r * 6.283); o.p = TransformWorldToHClip(o.w); return o;
            }
            half4 F(A i) : SV_Target
            {
                float2 u = i.w.xz, ku = (u - _DnKiyiYer.xy) / _DnKiyiYer.z + .5, kc = clamp(ku, .002, .998);
                float dv = max(0., -SAMPLE_TEXTURE2D(_DnKiyi, sampler_DnKiyi, kc).r) + length((ku - kc) * _DnKiyiYer.z), nq = DnGurultu(u * .06) * .6 + DnGurultu(u * .17 + 4.) * .4;
                float3 c = lerp(float3(.30, .50, .50), float3(.076, .225, .280), smoothstep(.5, 9. + 9. * nq, dv)); c = lerp(c, float3(.046, .142, .195), smoothstep(22., 150., dv + 60. * (nq - .5))); c *= .82 + .36 * DnGurultu(u * .017 + 9.);
                float w1 = 2.0 + 2.4 * DnGurultu(u * .11 + 2.), K = 1. - smoothstep(w1 - .15, w1 + .35, dv), w2 = w1 + 3.2 + 2. * DnGurultu(u * .07 + 30.); K = max(K, .30 * (1. - smoothstep(.2, .55, abs(dv - w2))) * smoothstep(.35, .6, DnGurultu(u * .09 + 11.)));
                c = lerp(c, float3(.93, .96, .96), K);
                float3 n = normalize(cross(ddy(i.w), ddx(i.w))); if (n.y < 0.) n = -n;
                float3 v = normalize(_WorldSpaceCameraPos - i.w); float g = DnGolgeAl(i.w); float3 gun = _DnGunesRenk.rgb * g, r = c * (gun * saturate(dot(n, _DnGunes.xyz)) + DnOrtam(n, 1));
                float cs = saturate(dot(n, v)), F0 = .02 + .98 * pow(1. - cs, 5.); float3 y = reflect(-v, n); y.y = abs(y.y); r = lerp(r, DnYansima(y, 1.), clamp(F0 * 1.6, 0., .75) * (1. - K));
                float3 h = normalize(v + _DnGunes.xyz); float nh = saturate(dot(n, h)), q = nh * nh * -.99934 + 1.; r += gun * min(.02 * .000655 / (q * q + 1e-6), 4.) * (1. - K);
                half4 s = DnSisHesap(-TransformWorldToView(i.w).z); return half4(DnTon(lerp(r, s.rgb, s.a), i.p), 1);
            }
            ENDHLSL
        }
    }
}
