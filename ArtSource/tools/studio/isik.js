// Yeni tarzın son katmanı (?yeni=1): temas gölgesi (derinlikten, iki ölçek), sıcak ışık / turkuaz gölge ayrımı, parlak yerlerde yumuşak ışıma, hafif kenar kararması.
// Unity karşılığı: URP SSAO (yarım çözünürlük) + Color Adjustments + Split Toning + Bloom + Vignette. cizim(R,S,cam) R.render yerine çağrılır.
const ISIK={ao:1.15,r1:.7,r2:5,dof:0};
const cizim=(()=>{let q;const vs='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const kur=R=>{const z=R.getDrawingBufferSize(new T.Vector2()),w=z.x,h=z.y,depth=new T.DepthTexture(w,h,T.UnsignedIntType),dr=new T.WebGLRenderTarget(w,h,{depthTexture:depth}),ar=new T.WebGLRenderTarget(w,h),br=new T.WebGLRenderTarget(w,h),b1=new T.WebGLRenderTarget(w>>2,h>>2),b2=new T.WebGLRenderTarget(w>>2,h>>2),col=new T.FramebufferTexture(w,h,T.RGBAFormat);col.minFilter=col.magFilter=T.LinearFilter;
 const px=new T.Vector2(1/w,1/h),mk=(u,fs)=>new T.ShaderMaterial({uniforms:u,vertexShader:vs,fragmentShader:'varying vec2 u;\n'+fs,depthTest:false,depthWrite:false,toneMapped:false}),V1=x=>({value:x});
 const LZ='uniform float nr,fr;float lz(float d){return nr*fr/(fr-d*(fr-nr));}\n';
 const ao=mk({d:V1(depth),px:V1(px),nr:V1(1),fr:V1(1),pj:V1(new T.Vector2()),r1:V1(1),r2:V1(1)},LZ+`uniform sampler2D d;uniform vec2 px,pj;uniform float r1,r2;vec3 P(vec2 c){float z=lz(texture2D(d,c).x);return vec3((c*2.-1.)/pj*z,-z);}
  float tur(vec3 p,vec3 n,float r,float s){float o=0.,k=min(r*pj.y*.5/-p.z,.22),a=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.283+s;for(int i=0;i<14;i++){float f=(float(i)+.5)/14.;vec2 c=u+vec2(cos(a),sin(a))*f*k*vec2(px.x/px.y,1.);a+=2.39996;vec3 v=P(clamp(c,0.,1.))-p;float vv=dot(v,v);o+=max(0.,dot(v,n)-.02*r-.0015*-p.z)/(vv+.04*r*r)*r*max(0.,1.-vv/(r*r*1.6));}return o/14.;}
  void main(){vec3 p=P(u);if(-p.z>fr*.6){gl_FragColor=vec4(1.);return;}vec3 a=P(u+vec2(px.x,0.))-p,b=p-P(u-vec2(px.x,0.)),c=P(u+vec2(0.,px.y))-p,e=p-P(u-vec2(0.,px.y));vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(e.z)?c:e));float o=tur(p,n,r1,0.)*1.1+tur(p,n,r2,1.7)*1.25;gl_FragColor=vec4(clamp(1.-o,0.,1.));}`);
 const bl=mk({a:V1(ar.texture),d:V1(depth),px:V1(px),nr:V1(1),fr:V1(1)},LZ+`uniform sampler2D a,d;uniform vec2 px;void main(){float z=lz(texture2D(d,u).x),s=0.,w=0.;for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){vec2 c=u+vec2(float(i),float(j))*px*1.5;float k=exp(-abs(lz(texture2D(d,c).x)-z)*(6./(1.+z*.12)));s+=texture2D(a,c).x*k;w+=k;}gl_FragColor=vec4(s/w);}`);
 const pr=mk({c:V1(col),s:V1(.74)},'uniform sampler2D c;uniform float s;void main(){vec3 q=texture2D(c,u).rgb;float l=max(q.r,max(q.g,q.b));gl_FragColor=vec4(q*smoothstep(s,1.,l),1.);}');
 const gs=mk({c:V1(null),k:V1(new T.Vector2())},'uniform sampler2D c;uniform vec2 k;void main(){vec4 s=vec4(0.);float w=0.;for(int i=-7;i<=7;i++){float g=exp(-float(i*i)/22.);s+=texture2D(c,u+k*float(i))*g;w+=g;}gl_FragColor=s/w;}');
 const son=mk({c:V1(col),a:V1(br.texture),b:V1(b1.texture),d:V1(depth),px:V1(px),nr:V1(1),fr:V1(1),ko:V1(1),dof:V1(0),fz:V1(0)},LZ+`uniform sampler2D c,a,b,d;uniform vec2 px;uniform float ko,dof,fz;
  void main(){vec2 v=u-.5;float z=lz(texture2D(d,u).x);vec3 q;float o=pow(texture2D(a,u).x,ko);
  if(dof>0.){float r=dof*clamp(abs(z-fz)/fz*2.2-.18,0.,1.);q=vec3(0.);float w=0.,t=0.;for(int i=0;i<24;i++){t+=2.39996;vec2 k=u+vec2(cos(t),sin(t))*sqrt((float(i)+.5)/24.)*r*px;q+=texture2D(c,k).rgb;w+=1.;}q/=w;}else q=texture2D(c,u).rgb;
  q*=mix(vec3(.30,.36,.46),vec3(1.),o);
  float l=dot(q,vec3(.3,.59,.11));q=mix(vec3(l),q,.93);
  q+=mix(vec3(-.012,.012,.030),vec3(.022,.008,-.018),smoothstep(.15,.85,l));
  q=mix(q,q*q*(3.-2.*q),.26);q=1.-(1.-q)*(1.-texture2D(b,u).rgb*vec3(.34,.30,.24));
  q*=1.-.30*smoothstep(.35,.95,length(v*vec2(1.,.95))*1.25);gl_FragColor=vec4(q,1.);}`);
 const tri=new T.Mesh(new T.PlaneGeometry(2,2),ao);tri.frustumCulled=false;const sc=new T.Scene();sc.add(tri);const om=new T.MeshBasicMaterial({side:T.DoubleSide,fog:false});return{w,h,dr,ar,br,b1,b2,col,ao,bl,pr,gs,son,tri,sc,om,cm:new T.Camera()}};
return(R,S,cam)=>{if(!NEW){R.render(S,cam);return}q=q||kur(R);const g=(m,t)=>{q.tri.material=m;R.setRenderTarget(t);R.render(q.sc,q.cm)};cam.layers.enable(1);R.setRenderTarget(null);R.render(S,cam);R.copyFramebufferToTexture(new T.Vector2(0,0),q.col);
 const sh=R.shadowMap.autoUpdate,bg=S.background;R.shadowMap.autoUpdate=false;S.background=null;cam.layers.disable(1);S.overrideMaterial=q.om;R.setRenderTarget(q.dr);R.clear();R.render(S,cam);S.overrideMaterial=null;S.background=bg;cam.layers.enable(1);R.shadowMap.autoUpdate=sh;
 for(const m of[q.ao,q.bl,q.son]){m.uniforms.nr.value=cam.near;m.uniforms.fr.value=cam.far}q.ao.uniforms.pj.value.set(cam.projectionMatrix.elements[0],cam.projectionMatrix.elements[5]);q.ao.uniforms.r1.value=ISIK.r1;q.ao.uniforms.r2.value=ISIK.r2;q.son.uniforms.ko.value=ISIK.ao;q.son.uniforms.dof.value=ISIK.dof;q.son.uniforms.fz.value=ISIK.fz||30;
 g(q.ao,q.ar);g(q.bl,q.br);g(q.pr,q.b1);q.gs.uniforms.c.value=q.b1.texture;q.gs.uniforms.k.value.set(4/q.w*1.3,0);g(q.gs,q.b2);q.gs.uniforms.c.value=q.b2.texture;q.gs.uniforms.k.value.set(0,4/q.h*1.3);g(q.gs,q.b1);g(q.son,null)}})();

// durgun resimler için üçgen yüzlü deniz: kıyı(z) sahilin x sınırı ya da köşe kontrolü
const denizYuzu=(x0,x1,z0,z1,q,y,ic=()=>true)=>{const p=[],c=[],nx=Math.round((x1-x0)/q),nz=Math.round((z1-z0)/q),P=[],a=lin(L.liq.c[0]),b=lin(L.liq.c[1]),k=lin(L.liq.c[2]);for(let i=0;i<=nx;i++)for(let j=0;j<=nz;j++)P.push([x0+(x1-x0)*i/nx+(i&&i<nx?rnd(-.3,.3)*q:0),y+rnd(-.05,.05)*q,z0+(z1-z0)*j/nz+(j&&j<nz?rnd(-.3,.3)*q:0)]);const at=(i,j)=>P[i*(nz+1)+j];
 for(let i=0;i<nx;i++)for(let j=0;j<nz;j++)for(const t of[[at(i,j),at(i,j+1),at(i+1,j)],[at(i+1,j),at(i,j+1),at(i+1,j+1)]]){if(!t.some(v=>ic(v[0],v[2])))continue;const u=rnd(),e=a.clone().lerp(b,u*.9);if(u>.93)e.lerp(k,.4);for(const v of t){p.push(...v);c.push(e.r,e.g,e.b)}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.computeVertexNormals();const m=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:.6,flatShading:true}));m.receiveShadow=true;return m};
