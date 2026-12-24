// dunyalar.js + gok.js'teki gök, manzara ve doğa olayı seçimini bölüm verisine yazar: node ArtSource/bolumler/yaz.js <dünya>…
const fs=require('fs'),p=require('path'),St=p.join(__dirname,'..','tools','studio');
for(const W of process.argv.slice(2)){
 const src=fs.readFileSync(p.join(St,'dunyalar.js'),'utf8'),g=fs.readFileSync(p.join(St,'gok.js'),'utf8'),i=g.indexOf('['),blok=g.slice(g.search(/sehir\s*:\s*\[/)),G=new Function('return '+blok.slice(blok.indexOf('['),blok.indexOf(']};')+1))();
 const DN=new Function('G','NEW','W','L',src.replace(/if\(NEW&&DN\[W\]\)[^\n]*/,'')+';return DN')(G,0,'',{});const B=DN[W].gok(G);
 for(const f of['dunyalar.json','bolumler.json']){const F=p.join(__dirname,f);let s=fs.readFileSync(F,'utf8');const J=JSON.parse(s),l=Array.isArray(J)?J:J.dunyalar,w=l.find(q=>q.key===W);
  if(f[0]==='d')w.bolum=w.bolum.map((b,n)=>`${b.split('|')[0]}||${B[n].ad}|${B[n].hero.join(',')}|${B[n].kuzey?'kuzey_isigi':B[n].tipi?'tipi':B[n].doga}`);
  else w.bolumler.forEach((b,n)=>{b.gok=B[n].ad;b.manzara=B[n].hero;b.doga=B[n].kuzey?'kuzey_isigi':B[n].tipi?'tipi':B[n].doga;b.olaylar=[];const q=b.parcalar;delete b.parcalar;b.parcalar=q});
  fs.writeFileSync(F,f[0]==='d'?'[\n'+l.map(q=>JSON.stringify(q)).join(',\n')+'\n]\n':JSON.stringify(J))}
 console.log(W,B.map(b=>b.ad).join(' · '))}
