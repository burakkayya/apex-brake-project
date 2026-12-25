// Modeller ve zemin: köşe rengi (sRGB) + ışık sınıfı (a), köşe gölge payı (normal.w). _Zemin: ince tane ve leke; _Araba: parlak boya.
Shader "ApexBrake/Dunya/Nesne"
{
    Properties
    {
        [Toggle(_ZEMIN)] _Zemin ("Zemin tanesi", Float) = 0
        [Toggle(_ARABA)] _Araba ("Araba boyasi", Float) = 0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Yuz", Float) = 0
        _Kay ("Derinlik kaydirma", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }
        Pass
        {
            Name "Forward" Tags { "LightMode" = "UniversalForward" }
            Cull [_Cull] Offset [_Kay], [_Kay]
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma shader_feature_local _ZEMIN
            #pragma shader_feature_local _ARABA
            #include "DunyaOrtak.hlsl"
            struct Ara { float4 p : SV_POSITION; float3 w : TEXCOORD0; half4 n : TEXCOORD1; half4 c : COLOR; half4 sis : TEXCOORD2; };
            Ara V(DnGiris i)
            {
                Ara o; UNITY_SETUP_INSTANCE_ID(i);
                o.w = TransformObjectToWorld(i.k.xyz); o.p = TransformWorldToHClip(o.w);
                o.n = half4(TransformObjectToWorldNormal(i.n.xyz), saturate(i.n.w));
                o.c = half4(DnLin(i.c.rgb), i.c.a * 255.0); o.sis = DnSisHesap(-TransformWorldToView(o.w).z);
                return o;
            }
            half4 F(Ara i, bool on : SV_IsFrontFace) : SV_Target
            {
                half3 n = normalize(i.n.xyz), a = i.c.rgb; if (!on) n = -n;
                half ao = i.n.w; int sinif = (int)(i.c.a + 0.5h);
                #ifdef _ZEMIN
                    half z1 = DnGurultu(i.w.xz * 0.35) * 0.6h + DnGurultu(i.w.xz * 1.3 + 37.0) * 0.4h;
                    half z2 = SAMPLE_TEXTURE2D(_DnGurultu, sampler_DnGurultu, i.w.xz * 0.36).g;
                    a *= 0.90h + 0.20h * z1 + (z2 - 0.5h) * 0.22h * DnSs(26.0h, 3.0h, length(i.w - _WorldSpaceCameraPos));
                #endif
                half ndl = saturate(dot(n, _DnGunes.xyz)); half g = ndl > 0.0h ? DnGolgeAl(i.w) : 0.0h;
                half3 gun = _DnGunesRenk.rgb * (ndl * g), r = a * gun, orta = DnOrtam(n, ao), v = normalize(_WorldSpaceCameraPos - i.w);
                half c1 = 1.0h - saturate(dot(n, v)), c5 = c1 * c1; c5 *= c5 * c1;
                #ifdef _ARABA
                    r += a * orta;
                    float3 y = reflect(-v, n); half f = 0.045h + 0.62h * c5;
                    r = r * (1.0h - f) + DnYansima(y, sinif == 1 ? 1.0h : 3.2h) * f * (0.35h + 0.65h * ao) * 1.1h;
                    half3 h = normalize(v + _DnGunes.xyz); half nh = saturate(dot(n, h)), q = nh * nh * -0.9919h + 1.0h;
                    r += gun * min(0.0081h * 0.0125h / (q * q + 1e-4h), 3.0h);
                    if (sinif == 1) r += DnYansima(y, 0.0h) * (0.12h + 0.5h * c5);
                #else
                    r += (a + 0.023h) * orta + gun * DnMatParlama(n, v, ndl);   // mat yüzeyin gök ve güneş yansıması: alçak güneşe bakınca yol altın parlar
                    if (sinif == 1)
                    {
                        float3 y = reflect(-v, n); r += DnYansima(y, 0.5h) * (0.16h + 0.84h * c5) * (0.3h + 0.7h * ao);
                        float3 ic = floor(i.w / float3(2.6, 3.1, 2.6)); half h = frac(sin(dot(ic, float3(12.9, 78.2, 37.7))) * 43758.5);
                        r += _DnGece.x * step(0.52h, h) * step(abs(n.y), 0.5h) * lerp(half3(1.0h, 0.56h, 0.20h), half3(1.0h, 0.80h, 0.50h), frac(h * 7.0h));
                    }
                    else if (sinif == 2) r += _DnGece.y * half3(5.0h, 4.4h, 3.2h);
                    else if (sinif == 3) r += _DnGece.z * a * half3(2.6h, 2.2h, 2.0h);
                    else if (sinif == 5) { float3 y = reflect(-v, n); y.y = abs(y.y); r += min(DnYansima(y, 4.0h), 1.1h) * (0.04h + 0.70h * c5) * (0.55h + 0.45h * DnGurultu(i.w.xz * 0.25)); }
                    half mx = max(a.r, max(a.g, a.b)), mn = min(a.r, min(a.g, a.b));
                    r += a * (_DnAyar.w * DnSs(0.35h, 0.8h, mx) * DnSs(0.55h, 0.9h, (mx - mn) / max(mx, 0.01h)));
                #endif
                return half4(DnTon(lerp(r, i.sis.rgb, i.sis.a), i.p), 1.0h);
            }
            ENDHLSL
        }
        Pass { Name "ShadowCaster" Tags { "LightMode" = "ShadowCaster" } ZWrite On ColorMask 0 Cull Off
            HLSLPROGRAM
            #pragma vertex DnGolgeV
            #pragma fragment DnBosF
            #pragma multi_compile_instancing
            #include "DunyaOrtak.hlsl"
            ENDHLSL }
        Pass { Name "DepthOnly" Tags { "LightMode" = "DepthOnly" } ZWrite On ColorMask 0 Cull Off
            HLSLPROGRAM
            #pragma vertex DnDerinV
            #pragma fragment DnBosF
            #pragma multi_compile_instancing
            #include "DunyaOrtak.hlsl"
            ENDHLSL }
    }
}
