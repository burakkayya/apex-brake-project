// Havadaki tanecikler (kar, yağmur, kum, yaprak, kor, toz) ve hız çizgileri. Yer köşe gölgelendiricisinde bulunur: her tanecik dünyada
// durur, kameranın çevresindeki kutuya sarılır, kameraya göre hızı yönünde uzar. İşlemciye yük olmaz.
Shader "ApexBrake/Dunya/Hava"
{
    SubShader
    {
        Tags { "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent+20" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #include "DunyaOrtak.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _HvKutu, _HvMerkez, _HvRuzgar, _HvBoy, _HvRenk, _HvRenk2, _HvKamHiz, _HvTur;   // Boy: en, boy, uzama (sn), salınım; Tur: x yaprak, y toplamalı, z eksen boşluğu (m)
            CBUFFER_END
            struct G { float3 k : POSITION; float2 u : TEXCOORD0; float2 r : TEXCOORD1; };
            struct A { float4 p : SV_POSITION; float2 u : TEXCOORD0; half4 c : COLOR; half4 sis : TEXCOORD1; };
            A V(G i)
            {
                A o; float t = _Time.y; float3 b = _HvKutu.xyz, rz = _HvRuzgar.xyz * (0.7 + 0.6 * i.r.x);
                float3 f = frac(i.k + (rz * t - _HvMerkez.xyz) / b), p = _HvMerkez.xyz + (f - 0.5) * b;
                p += _HvBoy.w * float3(sin(t * (0.8 + i.r.y) + i.r.x * 40.0), 0.35 * sin(t * 1.3 + i.r.y * 50.0), cos(t * (0.7 + i.r.x) + i.r.y * 40.0));
                float3 bag = rz - _HvKamHiz.xyz, bak = p - _WorldSpaceCameraPos; float hz = length(bag), uz = length(bak); bak /= max(uz, 0.01);
                float3 d = bag / max(hz, 0.01), y = normalize(cross(d, bak) + 1e-4); float boy = _HvBoy.y + hz * _HvBoy.z, en = _HvBoy.x * (0.6 + 0.8 * i.r.y);
                if (_HvTur.x > 0.5)
                {
                    float q = t * (2.0 + 3.0 * i.r.x) + i.r.y * 60.0; d = normalize(float3(cos(q), 0.7 * sin(q * 0.7), sin(q))); y = normalize(cross(d, float3(sin(q * 0.6), 1.0, cos(q * 0.8)))); boy = _HvBoy.y * (0.6 + 0.8 * i.r.y);
                }
                float3 w = p + d * (i.u.y * boy * 0.5) + y * (i.u.x * en * 0.5);
                float3 v = TransformWorldToView(p); half s = DnSs(1.2h, 3.5h, uz);
                float3 e = min(f, 1.0 - f) * 8.0; s *= saturate(min(e.x, min(e.y, e.z)));
                if (_HvTur.z > 0.0) s *= DnSs(_HvTur.z * 0.6h, _HvTur.z, length(v.xy));
                o.p = TransformWorldToHClip(w); o.u = i.u; o.c = half4(lerp(_HvRenk.rgb, _HvRenk2.rgb, step(0.5, i.r.x)), _HvRenk.a * s); o.sis = DnSisHesap(-v.z);
                if (_HvTur.y < 0.5) o.c.rgb *= DnOrtam(half3(0, 1, 0), 1.0h) + _DnGunesRenk.rgb * 0.35h;
                return o;
            }
            half4 F(A i) : SV_Target
            {
                half2 q = i.u * i.u; half a = _HvTur.x > 0.5 ? step(abs(i.u.x) + 0.55h * q.y, 0.95h) : (1.0h - q.x) * (1.0h - q.y * q.y); a *= i.c.a;
                if (_HvTur.y > 0.5) return half4(i.c.rgb * a, 0);
                return half4(DnTon(lerp(i.c.rgb, i.sis.rgb, i.sis.a), i.p) * a, a);
            }
            ENDHLSL
        }
    }
}
