// Bölümün göğü bir kez dokuya çizilir (x yön, y = karekök yükseklik).
Shader "Hidden/ApexBrake/Dunya/GokPisir"
{
    SubShader
    {
        ZTest Always ZWrite Off Cull Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
            float4 _Gs, _GTepe, _GOrta, _GUfuk, _GHale, _GRenk, _GBulut, _GBulutsu, _GTur;   // tur: kuzey, yıldız, gökkuşağı
            struct A { float4 p : SV_POSITION; float2 u : TEXCOORD0; };
            A V(uint i : SV_VertexID)
            {
                A o; float2 q = float2((i << 1) & 2, i & 2); o.p = float4(q * 2.0 - 1.0, 0.5, 1.0); o.u = q;
                #if UNITY_UV_STARTS_AT_TOP
                    o.u.y = 1.0 - o.u.y;
                #endif
                return o;
            }
            float h3(float3 p) { p = frac(p * .3183099 + .1); p *= 17.; return frac(p.x * p.y * p.z * (p.x + p.y + p.z)); }
            float n3(float3 x)
            {
                float3 i = floor(x), f = frac(x); f = f * f * (3. - 2. * f);
                return lerp(lerp(lerp(h3(i), h3(i + float3(1, 0, 0)), f.x), lerp(h3(i + float3(0, 1, 0)), h3(i + float3(1, 1, 0)), f.x), f.y),
                            lerp(lerp(h3(i + float3(0, 0, 1)), h3(i + float3(1, 0, 1)), f.x), lerp(h3(i + float3(0, 1, 1)), h3(i + float3(1, 1, 1)), f.x), f.y), f.z);
            }
            float4 F(A z) : SV_Target
            {
                float a = (z.u.x - .5) * 6.2831853, e = z.u.y * z.u.y * 1.5707963; float3 d = float3(sin(a) * cos(e), sin(e), cos(a) * cos(e)), s = _Gs.xyz;
                float h = max(d.y, 0.), mu = max(dot(d, s), 0.);
                float3 k = lerp(_GUfuk.rgb, _GOrta.rgb, 1. - exp(-h * 7.5)); k = lerp(k, _GTepe.rgb, 1. - exp(-h * h * 4.6 - h * .9));
                float3 ds = normalize(float3(s.x, .02, s.z)); float yn = max(dot(normalize(float3(d.x, .0001, d.z)), ds), 0.);
                k += _GHale.rgb * (.42 * pow(mu, 10.) + .9 * pow(mu, 70.) + .30 * pow(yn, 5.) * exp(-h * 7.)); k += _GRenk.rgb * (smoothstep(.99972, .99990, mu) * 26. + pow(mu, 1800.) * 5.);
                if (_GTur.x > 0.)
                {
                    float3 N = 0.;
                    for (int i = 0; i < 3; i++)
                    {
                        float f = i, w = a * (2.1 + f * .7) + f * 2.3, y0 = .15 + f * .10 + .055 * sin(w) + .030 * sin(w * 2.7 + 1.), r = (d.y - y0) / (.20 + .05 * f), q = step(0., r) * exp(-r * 2.6) * smoothstep(0., .05, r);
                        q *= .42 + .58 * n3(float3(a * 34. + f * 9., 1., f)) * (.6 + .8 * n3(float3(a * 110., 3., f))); q *= smoothstep(.12, .62, n3(float3(a * 2.2 + f * 4., 7., f)));
                        N += q * lerp(float3(.10, 1.15, .55), float3(.55, .22, 1.05), smoothstep(.05, 1.1, r));
                    }
                    k += N * _GTur.x;
                }
                if (dot(_GBulutsu.rgb, 1.) > 0.)
                {
                    float3 q = d * 2.1 + float3(_GBulutsu.w, 3., 1.); float w = n3(q) * .55 + n3(q * 2.3 + 5.) * .30 + n3(q * 5.1 + 9.) * .15, y = abs(d.y - .42 - .22 * sin(a * 1.3 + _GBulutsu.w));
                    k += _GBulutsu.rgb * smoothstep(.40, .78, w) * (1. - smoothstep(.0, .52, y)) * smoothstep(.04, .22, h);
                    float3 u = d * 120., i = floor(u), f = frac(u) - .5; float r = h3(i + 17.);
                    k += step(.993, r) * (1. - smoothstep(.0, .34, length(f))) * smoothstep(.10, .34, h) * lerp(float3(1., .86, .62), float3(.66, .84, 1.2), frac(r * 991.)) * 1.5;
                }
                if (_GTur.y > 0.) { float3 q = d * 210., i = floor(q), f = frac(q) - .5; float r = h3(i + 7.); k += step(.988, r) * (1. - smoothstep(.0, .30, length(f))) * smoothstep(.12, .5, h) * float3(.9, .95, 1.1) * (r - .985) * 90.; }
                { float2 q = d.xz / (d.y + .16); float c = n3(float3(q * float2(1.1, 3.2) + n3(float3(q * 1.7, 2.)) * 1.4, 5.)) * .6 + n3(float3(q * float2(3., 9.), 8.)) * .4; k = lerp(k, _GBulut.rgb * .62 + k * .35, smoothstep(.60, .95, c) * .05 * smoothstep(.05, .35, d.y)); }
                if (_GTur.z > 0.)
                {
                    float g = degrees(acos(clamp(dot(d, -s), -1., 1.))), t = (g - 39.6) / 3.6, q = dot(k, float3(.3, .6, .1));
                    if (t > 0. && t < 1.) { float3 c = saturate(float3(1.5 - abs(4. * t - 3.4), 1.5 - abs(4. * t - 2.1), 1.5 - abs(4. * t - .8))); k = lerp(k, k * .55 + c * (.55 + q * .5), sin(t * 3.1416) * .62 * smoothstep(-.01, .04, d.y)); }
                    k *= 1. + .14 * (1. - smoothstep(36., 40., g));
                }
                return float4(k, 1.);
            }
            ENDHLSL
        }
    }
}
