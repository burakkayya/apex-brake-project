// Işık taşması ve güneş huzmesi. Işıyan yüzeyler görüntünün alfasına 1 - ışıma yazar (DnIsima); parlayan yalnız onlardır: kar, bulut ve
// beyaz duvar parlamaz, HDR gerekmez. Küçük dokularda çalışır (1/4 … 1/32), son adımda görüntünün üstüne eklenir ve alfayı 1 yapar.
Shader "ApexBrake/Dunya/Parilti"
{
    HLSLINCLUDE
        #pragma target 3.0
        #pragma vertex Vert
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
        float4 _PrBoy;      // kaynağın bir pikseli (xy)
        float4 _PrGunes;    // güneşin ekrandaki yeri (xy), gücü (z), en/boy (w)
        float4 _PrAyar;     // taşma gücü, huzme gücü
        TEXTURE2D(_PrAlt); TEXTURE2D(_PrHuzme);
        half4 Al(float2 u) { return SAMPLE_TEXTURE2D_X_LOD(_BlitTexture, sampler_LinearClamp, u, 0); }
        half3 Dort(float2 u, float2 o) { return (Al(u + float2(o.x, o.y)).rgb + Al(u + float2(-o.x, o.y)).rgb + Al(u + float2(o.x, -o.y)).rgb + Al(u - o).rgb) * 0.25h; }
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" } ZTest Always ZWrite Off Cull Off
        Pass { Name "Isiyan"
            HLSLPROGRAM
            #pragma fragment F
            half3 I(float2 u) { half4 c = Al(u); half k = 1.0h - c.a, mx = max(c.r, max(c.g, c.b)), sat = (mx - min(c.r, min(c.g, c.b))) / max(mx, 0.02h); return c.rgb * (k * (1.0h + 1.6h * k) * (0.35h + 1.0h * sat)); }   // renkli ışık daha çok taşar, beyaz soldurmaz
            half4 F(Varyings i) : SV_Target { float2 u = i.texcoord, o = _PrBoy.xy; return half4((I(u + o) + I(u - o) + I(u + float2(o.x, -o.y)) + I(u + float2(-o.x, o.y))) * 0.25h, 1); }
            ENDHLSL }
        Pass { Name "Kucult"
            HLSLPROGRAM
            #pragma fragment F
            half4 F(Varyings i) : SV_Target { return half4(Al(i.texcoord).rgb * 0.2h + Dort(i.texcoord, _PrBoy.xy * 1.5) * 0.8h, 1); }
            ENDHLSL }
        Pass { Name "Buyut"
            HLSLPROGRAM
            #pragma fragment F
            half4 F(Varyings i) : SV_Target { return half4(SAMPLE_TEXTURE2D_LOD(_PrAlt, sampler_LinearClamp, i.texcoord, 0).rgb * 0.55h + Dort(i.texcoord, _PrBoy.xy) * 0.75h, 1); }
            ENDHLSL }
        Pass { Name "Huzme"   // güneşe doğru süpürme: ağacın, binanın, köprünün arasından ışın ışın süzülür
            HLSLPROGRAM
            #pragma fragment F
            half4 F(Varyings i) : SV_Target
            {
                float2 u = i.texcoord, g = _PrGunes.xy - u, a = g * (0.92 / 8.0); half3 t = 0; half w = 1.0h;
                [unroll] for (int s = 0; s < 8; s++) { float2 q = u + a * s, d = (q - _PrGunes.xy) * float2(_PrGunes.w, 1.0); half yak = saturate(1.0h - dot(d, d) * 9.0h); t += Al(q).rgb * (w * yak * yak); w *= 0.92h; }
                half soluk = saturate(1.0h - length(g * float2(_PrGunes.w, 1.0)) * 0.95h);
                return half4(t * (soluk * soluk * _PrGunes.z / 8.0h), 1);
            }
            ENDHLSL }
        Pass { Name "HuzmeYumusat"   // ilk süpürmenin adımları arasını doldurur (8 × 8 örnek): basamak ve desen görünmez
            HLSLPROGRAM
            #pragma fragment F
            half4 F(Varyings i) : SV_Target { float2 u = i.texcoord, a = (_PrGunes.xy - u) * (0.92 / 64.0); half3 t = 0; [unroll] for (int s = 0; s < 8; s++) t += Al(u + a * s).rgb; return half4(t * 0.125h, 1); }
            ENDHLSL }
        Pass { Name "Ekle" Blend OneMinusDstColor One, One Zero
            HLSLPROGRAM
            #pragma fragment F
            half4 F(Varyings i) : SV_Target { half3 h = SAMPLE_TEXTURE2D_LOD(_PrHuzme, sampler_LinearClamp, i.texcoord, 0).rgb; return half4(saturate(Al(i.texcoord).rgb * _PrAyar.x + h * _PrAyar.y), 1); }
            ENDHLSL }
    }
}
