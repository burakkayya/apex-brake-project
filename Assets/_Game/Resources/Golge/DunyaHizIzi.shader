// Hız izi: görüntü, arabanın gittiği noktadan dışarı doğru ışın ışın uzar. Oyuncunun arabası keskin kalır; frende şiddet sıfıra iner.
Shader "ApexBrake/Dunya/HizIzi"
{
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" }
        Pass
        {
            Name "HizIzi" ZTest Always ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vert
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            float4 _HzK;    // xy: kaçış noktası, z: şiddet, w: en/boy
            float4 _HzA;    // araba: merkez xy, yarıçap zw
            float4 _HzP;    // x: zaman, y: ufuk altı pay
            TEXTURE2D(_DnGurultu); SAMPLER(sampler_DnGurultu);
            half Ss(half a, half b, half x) { half t = saturate((x - a) / (b - a)); return t * t * (3.0h - 2.0h * t); }
            half Araba(float2 uv) { float2 q = (uv - _HzA.xy) / _HzA.zw; q *= q; return Ss(0.80h, 1.45h, dot(q, q)); }   // köşesi yuvarlak kutu
            half4 F(Varyings i) : SV_Target
            {
                float2 uv = i.texcoord, d = (uv - _HzK.xy) * float2(_HzK.w, 1.0);
                half3 net = SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv).rgb;
                half r = length(d), a = atan2(d.y, d.x) * 0.15915494;
                half n1 = SAMPLE_TEXTURE2D_LOD(_DnGurultu, sampler_DnGurultu, float2(a, _HzP.x), 0).r, n2 = SAMPLE_TEXTURE2D_LOD(_DnGurultu, sampler_DnGurultu, float2(a * 2.0 + 0.3, _HzP.x * 1.7 + 0.5), 0).r;
                half n = saturate(n1 * 0.65h + n2 * 0.35h);
                half yol = 1.0h - 0.62h * Ss(0.02h, 0.30h, -d.y) * Ss(0.42h, 0.10h, abs(d.x) / max(0.05h, r));      // önündeki yol okunur kalır
                half k = _HzK.z * (0.10h + 0.52h * n * n) * Ss(0.10h, 0.62h, r) * yol * Araba(uv);
                if (k < 0.004h) return half4(net, 1);
                half j = frac(52.9829189h * frac(dot(i.positionCS.xy, float2(0.06711056, 0.00583715)))), w = 1.0h; half3 t = net, m = net;
                float2 g = -(uv - _HzK.xy) * k;
                [unroll] for (int s = 0; s < 10; s++)
                {
                    half u = (s + j) * 0.1h; float2 q = uv + g * u; half b = (1.0h - 0.72h * u) * Araba(q);
                    half3 c = SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, q).rgb; t += c * b; w += b; m = max(m, c * (b * (1.0h - u)));   // uca doğru söner: örnekler arası taraklanma görünmez
                }
                half3 iz = t / w * 0.62h + m * 0.46h;                                                              // parlak yerler çizgi çizgi uzar
                return half4(lerp(net, iz, saturate(k * 14.0h)), 1);
            }
            ENDHLSL
        }
    }
}
