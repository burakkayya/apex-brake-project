// Yol yüzeyi: her dünyanın kendi zemini (kar, kum, çamur, çakıl, bazalt, taş, beton, asfalt). Doku: r ton, g yama, b çizgi (uzaklık olarak: her yakınlıkta keskin).
// Tekerlek izi yarış çizgisini izler; kenardan içeri çevrenin karı/kumu/otu taşar. Biçim fizikten gelir, fiziği değiştirmez. Kurallar: Scripts/Dunya/DunyaYol.cs
Shader "ApexBrake/Dunya/Yol"
{
    Properties { [NoScaleOffset] _Yuzey ("Yuzey", 2D) = "gray" {} }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }
        Pass
        {
            Name "Forward" Tags { "LightMode" = "UniversalForward" }
            Cull Back
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #include "DunyaOrtak.hlsl"
            TEXTURE2D(_Yuzey); SAMPLER(sampler_Yuzey);
            CBUFFER_START(UnityPerMaterial)
                half4 _R0, _R1;         // iki zemin tonu
                half4 _Yama;            // renk, parlaklık
                half4 _Cizgi;           // renk, ışıma
                half4 _Iz;              // renk, parlaklık
                half4 _IzAyar;          // örtme, kesiklik, ikinci iz çifti, iz yarı eni (m; gerçek lastik 0,11-0,15)
                half4 _Ort;             // kenar örtüsü rengi, genişliği (m)
                half4 _Ek;              // tane, bütün yüzeyin parlaklığı, ışıma yalnız kenarda (m; 0 her yer), büyük leke
            CBUFFER_END
            struct Giris { float4 k : POSITION; float3 n : NORMAL; float4 u : TEXCOORD0; };
            struct Ara { float4 p : SV_POSITION; float3 w : TEXCOORD0; half3 n : TEXCOORD1; float4 u : TEXCOORD2; half4 sis : TEXCOORD3; };
            Ara V(Giris i)
            {
                Ara o; o.w = TransformObjectToWorld(i.k.xyz); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); o.u = i.u; o.sis = DnSisHesap(-TransformWorldToView(o.w).z); return o;
            }
            half4 F(Ara i) : SV_Target
            {
                float l = i.u.x, s = i.u.y; half3 t = SAMPLE_TEXTURE2D(_Yuzey, sampler_Yuzey, float2(l / 16.0 + 0.5, s / 32.0)).rgb;
                float2 dx = ddx(i.u.xy), dy = ddy(i.u.xy); half a0 = length(dx), a1 = length(dy), mp = max(0.004h, 0.35h * max(a0, a1) + 0.65h * min(a0, a1)); // bir pikselin metresi
                half uzak = DnSs(60.0h, 18.0h, length(i.w - _WorldSpaceCameraPos));
                half g1 = DnGurultu(float2(l, s) * 0.22 + 11.0), g2 = DnGurultu(float2(l * 0.9, s * 0.55) + 71.0);

                half3 a = lerp(_R0.rgb, _R1.rgb, t.r); a *= 1.0h + (g1 - 0.5h) * _Ek.w;
                half m1 = saturate((t.g - 0.5h) * 0.60h / mp + 0.5h), m2 = saturate(((t.b - 0.5h) * 0.60h + 0.35h * max(mp, 0.031h)) / mp + 0.5h) * saturate(0.10h / mp);      // ince çizgi mip'te kaybolmasın, uzakta solsun
                half kiyi = saturate(1.0h - abs(t.g - 0.47h) * 0.60h / max(mp, 0.028h));     // yamanın ince kıyısı: çukur gibi okunur
                a = lerp(a, _Yama.rgb * (0.94h + 0.12h * t.r), m1); a *= 1.0h - 0.22h * kiyi * _Yama.a;
                half parlak = max(_Ek.y, m1 * _Yama.a);
                a = lerp(a, _Cizgi.a > 0.0h ? a * 0.35h : _Cizgi.rgb, m2 * 0.9h);      // ışıyan çatlak: kendisi koyu, ışığı aşağıda eklenir

                // tekerlek izi: yarış çizgisinin iki yanı + isteğe bağlı ikinci çift
                half q = l - i.u.z, sal = (DnGurultu(float2(s * 0.33, 5.0)) - 0.5h) * 0.7h, d1 = _IzAyar.w - abs(abs(q + sal) - 0.86h);
                half q2 = l + i.u.z * 0.45h + (DnGurultu(float2(s * 0.21, 91.0)) - 0.5h) * 2.4h, d2 = _IzAyar.w * 0.85h - abs(abs(abs(q2) - 3.3h) - 0.82h);
                half sert = clamp(0.16h / mp, 5.0h, 30.0h), kes = saturate((DnGurultu(float2(l * 2.6, s * 0.75) + 31.0) - 0.36h) * sert + 0.5h), kes2 = saturate((DnGurultu(float2(l * 1.7, s * 0.30) + 131.0) - 0.50h) * sert + 0.5h);
                half yum = max(mp, 0.03h), iz = saturate(d1 / yum + 0.5h) * lerp(1.0h, kes, _IzAyar.y), iz2 = saturate(d2 / yum + 0.5h) * kes2 * _IzAyar.z;
                half dudak = saturate(1.0h - abs(d1 + 0.05h) / max(0.05h, mp)) * _IzAyar.y;
                iz = max(iz, iz2) * _IzAyar.x * saturate(2.4h * _IzAyar.w / mp);      // iz lastik eni kadar; uzakta kalınlaşmaz, solar
                a = lerp(a, _Iz.rgb * (0.90h + 0.20h * t.r), iz); a *= 1.0h + 0.10h * dudak; parlak = max(parlak * (1.0h - iz), iz * _Iz.a);

                // çevre yola taşar: kar yığını, kum dili, ot
                half e = i.u.w - abs(l), kn = DnGurultu(float2(s * 0.42, sign(l) * 23.0 + 50.0)) * 0.65h + g2 * 0.35h, ort = _Ort.a > 0.0h ? saturate((_Ort.a * (kn * 1.9h - 0.45h) - e) / max(mp, 0.03h) + 0.5h) : 0.0h;
                half ort2 = _Ort.a > 0.0h ? saturate((_Ort.a * (kn * 1.9h - 0.10h) - e) / max(mp, 0.03h) + 0.5h) : 0.0h;     // önündeki ince serpinti
                a = lerp(a, lerp(a, _Ort.rgb, 0.42h), ort2); a = lerp(a, _Ort.rgb * (0.93h + 0.14h * g2), ort); parlak *= 1.0h - ort;

                half tane = SAMPLE_TEXTURE2D(_DnGurultu, sampler_DnGurultu, i.w.xz * 0.36).g; a *= 1.0h + (tane - 0.5h) * _Ek.x * uzak;

                // kabartma: doku tonunun ve tekerlek izinin eğimi yüzeyi büker; pürüz tona ve parlaklığa göre değişir
                half3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.w); half yakin = DnSs(46.0h, 10.0h, length(i.w - _WorldSpaceCameraPos));
                if (yakin > 0.01h)
                {
                    const float E = 0.09; float lod = max(1.5, log2(mp / 0.03125) + 0.6); float2 u0 = float2(l / 16.0 + 0.5, s / 32.0);      // yumuşak seviyeden: yakında doku kareleri görünmez
                    half h0 = SAMPLE_TEXTURE2D_LOD(_Yuzey, sampler_Yuzey, u0, lod).r, hx = SAMPLE_TEXTURE2D_LOD(_Yuzey, sampler_Yuzey, u0 + float2(E / 16.0, 0), lod).r - h0, hs = SAMPLE_TEXTURE2D_LOD(_Yuzey, sampler_Yuzey, u0 + float2(0, E / 32.0), lod).r - h0;
                    float det = dx.x * dy.y - dx.y * dy.x; float3 wx = ddx(i.w), wy = ddy(i.w); half3 T = normalize((wx * dy.y - wy * dx.y) * sign(det) + 1e-6), B = normalize((wy * dx.x - wx * dy.x) * sign(det) + 1e-6);
                    n = normalize(n - (T * hx + B * hs) * (2.0h * _R0.a * yakin * (1.0h - 0.6h * ort)));
                }
                half puruz = clamp(0.80h - 0.50h * parlak + (0.5h - t.r) * 0.45h, 0.24h, 0.95h);
                half ndl = saturate(dot(n, _DnGunes.xyz)), g = ndl > 0.0h ? DnGolgeAl(i.w) : 0.0h; half3 gun = _DnGunesRenk.rgb * (ndl * g);
                half c1 = 1.0h - saturate(dot(n, v)), c5 = c1 * c1; c5 *= c5 * c1;
                half3 r = a * gun + (a + 0.023h) * DnOrtam(n, 1.0h) + gun * (DnMatParlama(n, v, ndl) * (1.0h - parlak) + DnParlama(n, v, ndl, puruz) * (0.35h + 0.65h * parlak) * (1.0h - 0.7h * ort));
                if (parlak > 0.004h) { float3 y = reflect(-v, n); y.y = abs(y.y); r = r * (1.0h - 0.35h * parlak) + min(DnYansima(y, 3.0h - 2.2h * parlak), 1.6h) * parlak * (0.05h + 0.13h * DnSs(0.6h, 1.0h, parlak) + 0.80h * c5); }
                r += _Cizgi.rgb * (m2 * _Cizgi.a * (1.0h - ort) * (_Ek.z > 0.0h ? DnSs(_Ek.z, _Ek.z * 0.25h, e) : 1.0h));
                return half4(DnTon(lerp(r, i.sis.rgb, i.sis.a), i.p), DnIsima(m2 * _Cizgi.a * 0.5h * (1.0h - ort) * (_Ek.z > 0.0h ? DnSs(_Ek.z, _Ek.z * 0.25h, e) : 1.0h), i.sis.a));
            }
            ENDHLSL
        }
        Pass { Name "DepthOnly" Tags { "LightMode" = "DepthOnly" } ZWrite On ColorMask 0 Cull Off
            HLSLPROGRAM
            #pragma vertex DnDerinV
            #pragma fragment DnBosF
            #include "DunyaOrtak.hlsl"
            ENDHLSL }
    }
}
