// Dünyaların ortak ışığı: güneş + gölge, yöne göre gök ışığı, yerden seken ışık, sis, renk düzeltme (HDR ve son işleme gerekmez).
// Onaylanan stüdyo sahnesiyle aynı formüller: ArtSource/tools/studio/birikim.js, manzara.js, su.js.
#ifndef DUNYA_ORTAK
#define DUNYA_ORTAK
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

float4 _DnGunes;        // yön (xyz)
float4 _DnGunesRenk;    // renk × şiddet
float4 _DnOrtam[6];     // gök ışığı küpü: +x -x +y -y +z -z
float4 _DnSek;          // yerden seken ışık
float4 _DnSis;          // renk, yoğunluk
float4 _DnAyar;         // pozlama, doygunluk, kontrast, canlı renk ışıması
float4 _DnGece;         // cam ışığı, lamba yanar, kor yanar, ıslak yol
float4 _DnYansimaYer;   // ufkun altındaki yansıma rengi
TEXTURE2D(_DnGok); SAMPLER(sampler_DnGok);              // gök dokusu (mip'li)
TEXTURE2D(_DnGurultu); SAMPLER(sampler_DnGurultu);      // r: yumuşak gürültü, g: ince tane

struct DnGiris { float4 k : POSITION; float4 n : NORMAL; float4 c : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };

half3 DnLin(half3 c) { return c * (c * (c * 0.305306011h + 0.682171111h) + 0.012522878h); }
half DnSs(half a, half b, half x) { half t = saturate((x - a) / (b - a)); return t * t * (3.0h - 2.0h * t); }

float2 DnGokUV(float3 d) { return float2(atan2(d.x, d.z) * 0.15915494 + 0.5, sqrt(max(0.0, asin(clamp(d.y, -1.0, 1.0))) * 0.63661977)); }
half3 DnGokOku(float3 d, half lod) { return SAMPLE_TEXTURE2D_LOD(_DnGok, sampler_DnGok, DnGokUV(float3(d.x, max(d.y, 0.0004), d.z)), lod).rgb; }
half3 DnYansima(float3 d, half lod) { return lerp(_DnYansimaYer.rgb, min(DnGokOku(d, lod), 6.0h), DnSs(-0.04h, 0.02h, d.y)); }

half DnGurultu(float2 p) { return SAMPLE_TEXTURE2D(_DnGurultu, sampler_DnGurultu, p / 256.0).r; }

// yöne göre gök ışığı × gök açıklığı + seken ışık
half3 DnOrtam(half3 n, half ao)
{
    half3 q = n * n;
    half3 g = q.x * (n.x > 0 ? _DnOrtam[0].rgb : _DnOrtam[1].rgb) + q.y * (n.y > 0 ? _DnOrtam[2].rgb : _DnOrtam[3].rgb) + q.z * (n.z > 0 ? _DnOrtam[4].rgb : _DnOrtam[5].rgb);
    return g * ao + _DnSek.rgb * (0.25h - 0.25h * n.y) * (0.45h + 0.55h * ao);
}

half DnGolgeAl(float3 w)
{
    #if defined(_MAIN_LIGHT_SHADOWS) || defined(_MAIN_LIGHT_SHADOWS_CASCADE)
        return MainLightRealtimeShadow(TransformWorldToShadowCoord(w));
    #else
        return 1.0h;
    #endif
}

// mat yüzeyde (pürüz 0.92) güneş yansıması: GGX × görünürlük × Fresnel × pi (dağınık ışıkla aynı ölçek); gün batımında tam, öğlen kısık
half DnMatParlama(half3 n, half3 v, half nl)
{
    half3 h = normalize(v + _DnGunes.xyz); half nv = max(dot(n, v), 0.02h), nh = saturate(dot(n, h)), vh = saturate(dot(v, h));
    half d = 1.0h - 0.284h * nh * nh, g = nl * sqrt(0.284h * nv * nv + 0.716h) + nv * sqrt(0.284h * nl * nl + 0.716h);
    return saturate(1.25h - 1.4h * _DnGunes.y) * 0.358h / (d * d * max(g, 0.02h)) * (0.04h + 0.96h * exp2((-5.55473h * vh - 6.98316h) * vh));
}

half4 DnSisHesap(float z)   // rgb: sis rengi, a: miktar
{
    float d = max(0.0, z - 70.0);
    half a = 1.0 - exp(-pow(d * _DnSis.a, 1.35));
    return half4(lerp(_DnSis.rgb, _DnSis.rgb * half3(0.62h, 0.80h, 1.02h), DnSs(700.0h, 70.0h, z)), a);
}

// ACES + bölünmüş ton + kontrast; sonuç doğrusal uzayda (ekran sRGB'ye çevirir)
half3 DnTon(float3 q, float4 ekran)
{
    float2 v = ekran.xy / _ScaledScreenParams.xy - 0.5;
    q *= _DnAyar.x;
    q *= 1.0 - 0.26 * smoothstep(0.34, 0.90, length(v * float2(1.05, 0.95)));
    q = max(lerp(dot(q, float3(0.25, 0.65, 0.10)).xxx, q, _DnAyar.y), 0.0);
    q = float3(dot(q, float3(0.59719, 0.35458, 0.04823)), dot(q, float3(0.07600, 0.90834, 0.01566)), dot(q, float3(0.02840, 0.13383, 0.83777)));
    q = (q * (q + 0.0245786) - 0.000090537) / (q * (0.983729 * q + 0.4329510) + 0.238081);
    q = saturate(float3(dot(q, float3(1.60475, -0.53108, -0.07367)), dot(q, float3(-0.10208, 1.10813, -0.00605)), dot(q, float3(-0.00327, -0.07276, 1.07602))));
    q = q <= 0.0031308 ? q * 12.92 : 1.055 * pow(abs(q), 0.4166667) - 0.055;
    half l = dot(q, float3(0.3, 0.59, 0.11));
    q += lerp(half3(-0.010h, 0.004h, 0.022h), half3(0.016h, 0.006h, -0.014h), DnSs(0.12h, 0.8h, l));
    q = lerp(q, q * q * (3.0 - 2.0 * q), 0.35 * _DnAyar.z);
    return DnLin(saturate(q));
}

// Işıma payı (0..1): görüntünün alfasına 1 - pay yazılır, Parilti geçişi yalnız bunları çevreye taşırır.
half DnIsima(half g, half sis) { return 1.0h - saturate(g) * (1.0h - 0.75h * sis); }

// Pürüzü değişen yüzeyde güneş parlaması (GGX, dağınık ışıkla aynı ölçek)
half DnParlama(half3 n, half3 v, half nl, half puruz)
{
    half3 h = normalize(v + _DnGunes.xyz); half a = puruz * puruz, a2 = a * a, nh = saturate(dot(n, h)), vh = saturate(dot(v, h)), nv = max(dot(n, v), 0.05h);
    half d = nh * nh * (a2 - 1.0h) + 1.0h, g = lerp(2.0h * nl * nv, nl + nv, a);
    return min(a2 / (d * d + 1e-3h) * 0.5h / max(g, 0.05h) * (0.04h + 0.96h * exp2((-5.55473h * vh - 6.98316h) * vh)), 2.0h);
}

// ---- gölge ve derinlik geçişleri ----
float3 _LightDirection;
struct DnDerin { float4 p : SV_POSITION; };
DnDerin DnGolgeV(DnGiris i)
{
    DnDerin o; UNITY_SETUP_INSTANCE_ID(i);
    float3 w = TransformObjectToWorld(i.k.xyz), n = TransformObjectToWorldNormal(i.n.xyz);
    o.p = TransformWorldToHClip(ApplyShadowBias(w, n, _LightDirection));
    #if UNITY_REVERSED_Z
        o.p.z = min(o.p.z, UNITY_NEAR_CLIP_VALUE);
    #else
        o.p.z = max(o.p.z, UNITY_NEAR_CLIP_VALUE);
    #endif
    return o;
}
DnDerin DnDerinV(DnGiris i) { DnDerin o; UNITY_SETUP_INSTANCE_ID(i); o.p = TransformObjectToHClip(i.k.xyz); return o; }
half4 DnBosF() : SV_Target { return 0; }

// uzak düzlemin ötesindeki gök ve bulut kırpılmasın
float4 DnUzagaKoy(float4 p)
{
    #if UNITY_REVERSED_Z
        p.z = max(p.z, p.w * 1e-6);
    #else
        p.z = min(p.z, p.w * 0.999999);
    #endif
    return p;
}
#endif
