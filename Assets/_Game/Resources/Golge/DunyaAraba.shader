// Arabaların kendi gölgelendiricisi: katmanlı boya ve grafik, karbon dokusu, metal, kızaran fren diski, enerjiyle dolan arka imza,
// biriken çamur / kar / su ve köşe programında oynayan parçalar (hava freni, kapaklar, sürücü). Renk.a = malzeme (alt 4 bit) + kemik (üst 4 bit).
Shader "ApexBrake/Dunya/Araba"
{
    Properties
    {
        _DesenDoku ("Grafik atlasi (r, g: uzaklik)", 2D) = "black" {}
        _Boya2 ("Boya 2", Vector) = (0,0,0,0) _Boya3 ("Boya 3", Vector) = (1,1,1,0)
        _Desen ("Kare no, var, isima, sedef", Vector) = (0,0,0,0)
        _Kir ("Kir: miktar, tur (0 toz 1 kar 2 su), tohum", Vector) = (0,0,0,0) _KirRenk ("Kir rengi", Vector) = (0.2,0.15,0.1,0)
        _Isik ("Fren, enerji, bosalma, disk isisi", Vector) = (0,0,0,0)
        _KanatP ("Kanat y, z, aci, kalkis", Vector) = (1,-2,0,0) _KapakP ("Kapak x, y, z, aci", Vector) = (0,0,0,0) _Kokpit ("Koltuk y, z, x", Vector) = (0,0,0,0)
        _Kip ("Kanat, kapak, direksiyon, yatma", Vector) = (0,0,0,0) _Kip2 ("Kafa donusu, akis", Vector) = (0,0,0,0)
        [Toggle(_CAM)] _Cam ("Cam", Float) = 0 [Enum(UnityEngine.Rendering.BlendMode)] _Kay2 ("Kaynak", Float) = 1 [Enum(UnityEngine.Rendering.BlendMode)] _Hed ("Hedef", Float) = 0 _Yaz ("ZWrite", Float) = 1 [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Yuz", Float) = 0
    }
    HLSLINCLUDE
        #include "DunyaOrtak.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _Boya2, _Boya3, _Desen, _Kir, _KirRenk, _Isik, _KanatP, _KapakP, _Kokpit, _Kip, _Kip2; float _Cam, _Kay2, _Hed, _Yaz, _Cull;
        CBUFFER_END
        void Don(inout float2 p, float a) { float s, c; sincos(a, s, c); p = float2(p.x * c - p.y * s, p.x * s + p.y * c); }
        // parçaları kendi menteşesinde oynatır (model uzayı; x: sağ, z: ileri)
        void Kemik(int b, inout float3 p, inout float3 n)
        {
            if (b == 0) return;
            if (b == 1) { float a = _KanatP.z * _Kip.x; float2 q = p.yz - _KanatP.xy, m = n.yz; Don(q, a); Don(m, a); p.yz = q + _KanatP.xy; n.yz = m; p.y += _KanatP.w * _Kip.x; return; }
            if (b <= 3) { float y = b == 2 ? -1.0 : 1.0; float2 q = float2(p.x * y - _KapakP.x, p.z - _KapakP.z), m = float2(n.x * y, n.z); Don(q, _KapakP.w * _Kip.y); Don(m, _KapakP.w * _Kip.y); p.x = (q.x + _KapakP.x) * y; p.z = q.y + _KapakP.z; n.x = m.x * y; n.z = m.y; return; }
            if (b == 6) { float3 k = float3(0, 0.4067, -0.9135), o = float3(_Kokpit.z, _Kokpit.x + 0.33, _Kokpit.y + 0.30), q = p - o; float s, c; sincos(_Kip.z, s, c); p = q * c + cross(k, q) * s + k * dot(k, q) * (1 - c) + o; n = n * c + cross(k, n) * s + k * dot(k, n) * (1 - c); return; }
            if (b == 5) { float2 o = float2(_Kokpit.z, _Kokpit.y - 0.17), q = p.xz - o, m = n.xz; Don(q, -_Kip2.x); Don(m, -_Kip2.x); p.xz = q + o; n.xz = m; }
            float2 o2 = _Kokpit.zx, q2 = p.xy - o2, m2 = n.xy; Don(q2, -_Kip.w); Don(m2, -_Kip.w); p.xy = q2 + o2; n.xy = m2;
        }
    ENDHLSL
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }
        Pass
        {
            Name "Forward" Tags { "LightMode" = "UniversalForward" }
            Cull [_Cull] ZWrite [_Yaz] Blend [_Kay2] [_Hed]
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_local _ _CAM
            TEXTURE2D(_DesenDoku); SAMPLER(sampler_DesenDoku);
            struct Ara { float4 p : SV_POSITION; float3 w : TEXCOORD0; half4 n : TEXCOORD1; half4 c : COLOR; half4 sis : TEXCOORD2; float3 o : TEXCOORD3; half3 on : TEXCOORD4; };
            Ara V(DnGiris i)
            {
                Ara o; int k = (int)(i.c.a * 255.0 + 0.5); float3 p = i.k.xyz, n = i.n.xyz; o.o = p; o.on = n; Kemik(k >> 4, p, n);
                o.w = TransformObjectToWorld(p); o.p = TransformWorldToHClip(o.w); o.n = half4(TransformObjectToWorldNormal(n), saturate(i.n.w)); o.c = half4(i.c.rgb, k & 15); o.sis = DnSisHesap(-TransformWorldToView(o.w).z); return o;
            }
            // gök yansıması + ufukta akıp geçen siluetler: araba ilerledikçe boyada hareket eder
            half3 Yansi(float3 y, float3 w, half lod)
            {
                half3 g = DnYansima(y, lod); float az = atan2(y.x, y.z); float2 q = w.xz * 0.11 + float2(y.x, y.z) * 9.0;
                half t = 0.05h + 0.30h * SAMPLE_TEXTURE2D_LOD(_DnGurultu, sampler_DnGurultu, q / 64.0, 0).r; half k = DnSs(t + 0.05h, t - 0.05h, (half)y.y) * DnSs(-0.10h, 0.03h, (half)y.y);
                return lerp(g, _DnYansimaYer.rgb * 0.55h, k * 0.72h);
            }
            half4 F(Ara i, bool on : SV_IsFrontFace) : SV_Target
            {
                half3 n = normalize(i.n.xyz); if (!on) n = -n; half ao = i.n.w; int s = (int)(i.c.a + 0.5h); half3 a = DnLin(i.c.rgb); float3 v = normalize(_WorldSpaceCameraPos - i.w); half nv = saturate(dot(n, v));
                half fw = max(length(fwidth(i.o)), 1e-4);   // 1 pikselin model üstündeki boyu
                #ifndef _CAM
                if (s == 7)   // arka imza: ortadan uçlara enerjiyle dolar, frende hepsi parlar, boşalırken beyaz altın
                {
                    half esik = i.c.r, dolu = DnSs(esik - 0.03h, esik + 0.03h, _Isik.y * 1.04h) * step(0.004h, _Isik.y) * step(esik, 0.98h);
                    half3 r = half3(0.50h, 0.006h, 0.005h) + half3(2.0h, 0.01h, 0.10h) * _Isik.x; r = lerp(r, half3(2.9h, 1.02h, 0.07h) * (0.75h + 0.25h * _Isik.x), dolu * 0.92h); r = lerp(r, half3(4.2h, 2.7h, 1.0h), _Isik.z * dolu);
                    r *= 0.72h + 0.28h * nv; return half4(DnTon(lerp(r, i.sis.rgb, i.sis.a), i.p), DnIsima(0.30h + 0.55h * max(_Isik.x, dolu * 0.6h + _Isik.z * dolu), i.sis.a));
                }
                if (s == 5) return half4(DnTon(lerp(a * (1.6h + 0.8h * _DnGece.y), i.sis.rgb, i.sis.a), i.p), DnIsima(max(a.r, max(a.g, a.b)) * (0.45h + 0.45h * _DnGece.y), i.sis.a));
                #endif
                half lod = 1.6h, f0 = 0.045h, fk = 0.70h, dagit = 1.0h, parla = 1.0h, sedef = 0.0h, genis = 1.0h; half3 rf = 1.0h, isima = 0.0h; bool metal = false;
                if (s == 0)
                {
                    float2 q = float2((i.o.z + 2.5) / 5.0, (i.o.y + 1.05 - abs(i.o.x)) / 2.4); float kare = _Desen.x; float2 uv = float2((frac(kare * 0.5) * 2.0 + clamp(q.x, 0.004, 0.996)) * 0.5, 1.0 - (floor(kare * 0.5) + 1.0 - clamp(q.y, 0.008, 0.992)) / 8.0);
                    half2 t = SAMPLE_TEXTURE2D(_DesenDoku, sampler_DesenDoku, uv).rg; half2 e = max(fwidth(t), 0.012h), m = saturate((t - 0.5h) / e + 0.5h) * _Desen.y;
                    a = lerp(a, _Boya2.rgb, m.x); a = lerp(a, _Boya3.rgb, m.y); isima = _Boya3.rgb * (m.y * _Desen.z); sedef = _Desen.w;
                }
                if (s == 0 || s == 8)
                {
                    half c1 = 1.0h - nv; a = lerp(a, a * half3(0.55h, 0.75h, 1.35h) + half3(0.02h, 0.03h, 0.07h), sedef * c1 * c1);
                    half pul = SAMPLE_TEXTURE2D(_DnGurultu, sampler_DnGurultu, (i.o.xy + i.o.zz * 0.7) * 1.9).g; parla = 1.0h + (pul - 0.5h) * 1.4h * DnSs(0.014h, 0.004h, fw);   // metalik pul
                }
                else if (s == 2)   // karbon: çapraz dokuma, uzakta düz tona döner
                {
                    half3 an = abs(i.on); float2 q = (an.y > an.x && an.y > an.z ? i.o.xz : an.x > an.z ? i.o.zy : i.o.xy) * 42.0; float2 h = floor(q); half yon = frac((h.x + h.y) * 0.25) < 0.5 ? 1.0h : 0.0h; float2 g = frac(q) - 0.5;
                    half iplik = lerp(1.0h - 2.0h * (half)(g.x * g.x), 1.0h - 2.0h * (half)(g.y * g.y), yon) * lerp(0.62h, 1.25h, yon); a *= lerp(1.0h, iplik, DnSs(0.020h, 0.006h, fw)); lod = 2.6h; fk = 0.42h; f0 = 0.04h; genis = 0.16h;
                }
                else if (s == 3 || s == 6) { metal = true; lod = 3.0h; rf = a; f0 = 0.75h; fk = 0.25h; dagit = 0.35h; }
                else if (s == 1) { lod = 0.3h; fk = 0.85h; }
                else { f0 = 0.0h; fk = s == 9 ? 0.05h : 0.03h; lod = 5.0h; parla = 0.12h; }
                // kir, kar, su
                half kir = 0.0h;
                if (_Kir.x > 0.001)
                {
                    half3 an = abs(i.on); float2 q = an.y > max(an.x, an.z) ? i.o.xz : an.x > an.z ? i.o.zy : i.o.xy; half g1 = DnGurultu(q * 9.0 + _Kir.z) * 0.6h + SAMPLE_TEXTURE2D(_DnGurultu, sampler_DnGurultu, q * 0.55 + _Kir.z * 0.01).g * 0.4h;
                    if (_Kir.y < 1.5)
                    {
                        half alt = saturate((1.02h - (half)i.o.y) * 1.15h), dz = min(abs((half)i.o.z - 0.72h), abs((half)i.o.z + 1.92h)), sic = DnSs(0.62h, 0.05h, dz) * alt, ark = saturate(-i.on.z) * 0.45h, ust = saturate(i.on.y);
                        half yer = _Kir.y > 0.5 ? max(ust * 0.95h, alt * 0.75h + ark) : alt * alt * 0.95h + sic * 0.75h + ark + ust * 0.16h;
                        kir = saturate((_Kir.x * yer * 1.75h + (g1 - 0.5h) * 1.15h - 0.42h) * 3.2h) * (s == 1 ? 0.35h : 0.94h) * DnSs(0.0h, 0.12h, (half)_Kir.x);
                    }
                    else { half dam = SAMPLE_TEXTURE2D(_DnGurultu, sampler_DnGurultu, q * 1.1).g; n = normalize(n + (dam - 0.5h) * 0.34h * _Kir.x * DnSs(0.016h, 0.004h, fw)); lod = max(0.0h, lod - 1.2h); f0 += 0.03h * _Kir.x; }
                }
                a = lerp(a, _KirRenk.rgb * (0.80h + 0.4h * ao), kir); half temiz = 1.0h - kir * 0.93h; if (metal) dagit = lerp(dagit, 1.0h, kir);
                half ndl = saturate(dot(n, _DnGunes.xyz)), g = ndl > 0.0h ? DnGolgeAl(i.w) : 0.0h; half3 gun = _DnGunesRenk.rgb * (ndl * g), orta = DnOrtam(n, ao);
                half c1 = 1.0h - saturate(dot(n, v)), c5 = c1 * c1; c5 *= c5 * c1; half f = (f0 + fk * c5) * temiz; float3 y = reflect(-v, n); half3 yan = Yansi(y, i.w, lod);
                half3 hv = normalize(v + _DnGunes.xyz); half nh = saturate(dot(n, hv)), q2 = nh * nh * -0.9919h + 1.0h; half3 keskin = gun * min(0.0081h * 0.0125h / (q2 * q2 + 1e-4h), 3.0h) * temiz; half nh2 = nh * nh; nh2 *= nh2; nh2 *= nh2; nh2 *= nh2;
                #ifdef _CAM
                    half al = lerp(0.50h, 0.94h, c5); al = max(al, kir); half3 r = a * (gun * 0.35h + orta) * al * lerp(0.6h, 1.0h, kir) + yan * (0.055h + 0.85h * c5) * temiz + keskin; al = saturate(al + dot(yan, 0.10h) * c5);
                    return half4(DnTon(lerp(r, i.sis.rgb * al, i.sis.a), i.p), al);
                #else
                    half3 r = a * (gun + orta) * dagit * (1.0h - f * (metal ? 0.0h : 1.0h));
                    r += yan * rf * f * (0.30h + 0.70h * ao) * 1.08h; if (parla > 0.5h || metal) { r += keskin * (metal ? rf : 1.0h); r += gun * lerp(a, 1.0h, metal ? 0.0h : 0.12h) * nh2 * nh2 * (metal ? 1.6h : 0.75h) * parla * temiz * genis; }   // dar vernik ışığı + geniş metalik ışık
                    half isi = saturate(max(keskin.r, max(keskin.g, keskin.b)) * 0.22h) * (parla > 0.5h ? 0.6h : 0.0h) + max(isima.r, max(isima.g, isima.b)) * 0.5h;   // boyada güneş pırıltısı, ışıyan desen
                    if (s == 6) { half k = _Isik.w; isi = k * k; r += half3(3.4h, 0.34h, 0.02h) * k * k + half3(1.6h, 1.3h, 0.5h) * k * k * k * k * k; }   // kızaran disk
                    r += isima * temiz;
                    return half4(DnTon(lerp(r, i.sis.rgb, i.sis.a), i.p), DnIsima(isi, i.sis.a));
                #endif
            }
            ENDHLSL
        }
        Pass { Name "ShadowCaster" Tags { "LightMode" = "ShadowCaster" } ZWrite On ColorMask 0 Cull Off
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex GV
            #pragma fragment DnBosF
            DnDerin GV(DnGiris i) { Kemik((int)(i.c.a * 255.0 + 0.5) >> 4, i.k.xyz, i.n.xyz); return DnGolgeV(i); }
            ENDHLSL }
        Pass { Name "DepthOnly" Tags { "LightMode" = "DepthOnly" } ZWrite On ColorMask 0 Cull Off
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex DV
            #pragma fragment DnBosF
            DnDerin DV(DnGiris i) { Kemik((int)(i.c.a * 255.0 + 0.5) >> 4, i.k.xyz, i.n.xyz); return DnDerinV(i); }
            ENDHLSL }
    }
}
