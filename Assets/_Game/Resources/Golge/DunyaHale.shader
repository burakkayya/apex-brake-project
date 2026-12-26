// Araç lambasının halesi: kameraya dönen yumuşak ışık. normal.xy köşe, normal.z ön (+) / arka (−), renk.a genişlik.
Shader "ApexBrake/Dunya/Hale"
{
    Properties { _On ("On renk", Vector) = (1,1,1,1) _Fren ("Fren", Float) = 0 _Far ("Far gucu", Float) = 1 }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent+10" }
        Pass
        {
            Tags { "LightMode" = "UniversalForward" } Cull Off ZWrite Off Blend One One
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex V
            #pragma fragment F
            #include "DunyaOrtak.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _On; float _Fren, _Far;
            CBUFFER_END
            struct A { float4 p : SV_POSITION; float2 u : TEXCOORD0; half3 c : COLOR; };
            A V(DnGiris i)
            {
                A o; float3 w = TransformObjectToWorld(i.k.xyz), f = normalize(TransformObjectToWorldDir(float3(0, 0, 1))), d = _WorldSpaceCameraPos - w; float u = length(d); bool on = i.n.z > 0;
                float g = i.c.a, c = dot(f, d) / u * (on ? 1 : -1), v = smoothstep(.05, .65, c), z = on ? g * (3.4 + u * .04) : g * (1.5 + 3.2 * _Fren + u * .03);
                float3 q = TransformWorldToView(w); float yak = max(.3, 1.0 + z * .5 / min(q.z, -.01)); q *= yak; q.xy += sign(i.n.xy) * float2(1.25, 1) * z * .5 * yak;      // gövdenin önüne bakış çizgisi boyunca gelir: lambadan kaymaz
                o.p = v > .001 ? TransformWViewToHClip(q) : float4(2, 2, 2, 1);
                o.u = sign(i.n.xy); o.c = (on ? _On.rgb * .55 * (.5 + .5 * _Far) : half3(1, .022, .012) * (.03 + .72 * _Fren * _Fren)) * v * _DnAyar.x; return o;
            }
            half4 F(A i) : SV_Target { half r = saturate(1.0h - length(i.u)); return half4(i.c * pow(r, 6.5h), 1); }
            ENDHLSL
        }
    }
}
