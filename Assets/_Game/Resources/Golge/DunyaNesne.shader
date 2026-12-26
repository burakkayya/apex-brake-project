// Modeller ve zemin: köşe rengi (sRGB) + ışık sınıfı (a), köşe gölge payı (normal.w). _Zemin: ince tane ve leke; _Araba: parlak boya.
Shader "ApexBrake/Dunya/Nesne"
{
    Properties
    {
        [Toggle(_ZEMIN)] _Zemin ("Zemin tanesi", Float) = 0
        [Toggle(_ARABA)] _Araba ("Araba boyasi", Float) = 0
        [Toggle(_RUZGAR)] _Ruzgar ("Ruzgarda sallanir", Float) = 0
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
            #pragma multi_compile_local _ _ZEMIN _ARABA _RUZGAR
            #include "DunyaOrtak.hlsl"
            struct Ara { float4 p : SV_POSITION; float3 w : TEXCOORD0; half4 n : TEXCOORD1; half4 c : COLOR; half4 sis : TEXCOORD2; };
            Ara V(DnGiris i)
            {
                Ara o; UNITY_SETUP_INSTANCE_ID(i);
                o.w = TransformObjectToWorld(i.k.xyz);
                #ifdef _RUZGAR
                    float3 kok = float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23); float h = max(0.0, o.w.y - kok.y - 0.4), t = _Time.y, e = t * 0.55 - (kok.x + kok.z) * 0.045;
                    float esinti = 0.55 + 0.45 * sin(e) * sin(e * 0.43 + 1.7), s = sin(t * 1.9 + kok.x * 0.7 + kok.z * 0.4) * 0.6 + sin(t * 4.3 + o.w.x * 0.9 + o.w.y * 0.8) * 0.22 + 0.5;
                    o.w.xz += float2(0.86, 0.5) * (min(0.30, 0.0075 * h * h) * esinti * s);   // tepe daha çok sallanır, kök durur
                #endif
                o.p = TransformWorldToHClip(o.w);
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
                    half yakin = DnSs(26.0h, 3.0h, length(i.w - _WorldSpaceCameraPos)); a *= 0.90h + 0.20h * z1 + (z2 - 0.5h) * 0.22h * yakin;
                    if (yakin > 0.01h)      // hafif kabartma: toprak ve çim yakında düz levha gibi durmaz
                    {
                        float2 u = i.w.xz * 0.21; half k0 = SAMPLE_TEXTURE2D_LOD(_DnGurultu, sampler_DnGurultu, u, 1.0).g;
                        n = normalize(n + half3(k0 - SAMPLE_TEXTURE2D_LOD(_DnGurultu, sampler_DnGurultu, u + float2(0.03, 0), 1.0).g, 0.0h, k0 - SAMPLE_TEXTURE2D_LOD(_DnGurultu, sampler_DnGurultu, u + float2(0, 0.03), 1.0).g) * (0.55h * yakin));
                    }
                #endif
                half ndl = saturate(dot(n, _DnGunes.xyz)); half g = ndl > 0.0h ? DnGolgeAl(i.w) : 0.0h;
                half3 gun = _DnGunesRenk.rgb * (ndl * g), r = a * gun, orta = DnOrtam(n, ao), v = normalize(_WorldSpaceCameraPos - i.w);
                half c1 = 1.0h - saturate(dot(n, v)), c5 = c1 * c1, isi = 0.0h; c5 *= c5 * c1;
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
                        half yan = _DnGece.x * step(0.52h, h) * step(abs(n.y), 0.5h); isi = yan * 0.11h;
                        r += yan * lerp(half3(1.0h, 0.56h, 0.20h), half3(1.0h, 0.80h, 0.50h), frac(h * 7.0h));
                    }
                    else if (sinif == 2) { r += _DnGece.y * half3(5.0h, 4.4h, 3.2h); isi = _DnGece.y * 0.85h; }
                    else if (sinif == 3) { r += _DnGece.z * a * half3(2.6h, 2.2h, 2.0h); isi = _DnGece.z * 0.75h * max(a.r, max(a.g, a.b)); }
                    else if (sinif == 5) { float3 y = reflect(-v, n); y.y = abs(y.y); r += min(DnYansima(y, 4.0h), 1.1h) * (0.04h + 0.70h * c5) * (0.55h + 0.45h * DnGurultu(i.w.xz * 0.25)); }
                    half mx = max(a.r, max(a.g, a.b)), mn = min(a.r, min(a.g, a.b));
                    half canli = _DnAyar.w * DnSs(0.35h, 0.8h, mx) * DnSs(0.55h, 0.9h, (mx - mn) / max(mx, 0.01h)); r += a * canli; isi = max(isi, saturate(canli * 0.35h));
                #endif
                return half4(DnTon(lerp(r, i.sis.rgb, i.sis.a), i.p), DnIsima(isi, i.sis.a));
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
