Shader "ApexBrake/Dunya/Bulut"
{
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry+470" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" } Cull Off
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #include "DunyaOrtak.hlsl"
            float4 _DnBulutIsik, _DnBulutGolge;
            struct A { float4 p : SV_POSITION; float3 w : TEXCOORD0; half4 n : TEXCOORD1; };
            A V(DnGiris i) { A o; float3 w = TransformObjectToWorld(i.k.xyz); o.w = w - _WorldSpaceCameraPos; o.n = half4(TransformObjectToWorldNormal(i.n.xyz), i.k.y); o.p = DnUzagaKoy(TransformWorldToHClip(w)); return o; }
            half4 F(A i) : SV_Target
            {
                float3 d = normalize(i.w), m = normalize(i.n.xyz); float s = smoothstep(-.35, .85, dot(m, _DnGunes.xyz)), ar = pow(max(dot(d, _DnGunes.xyz), 0.), 6.), yk = smoothstep(-.2, 2.6, i.n.w), kn = 1. - abs(dot(m, d)); kn *= kn;
                float3 c = _DnBulutGolge.rgb * (.80 + .46 * m.y + .40 * yk) + _DnBulutIsik.rgb * (s * (.42 + .30 * yk) + ar * (.10 + .55 * kn) * (1. - .5 * s));
                c = lerp(c, DnGokOku(float3(d.x, max(d.y, .01), d.z), 0), lerp(.34, .05, smoothstep(.03, .24, d.y)));
                return half4(DnTon(c, i.p), 1);
            }
            ENDHLSL
        }
    }
}
