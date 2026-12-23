/* Arka plan silme. Her şey tarayıcıda çalışır; fotoğraf cihazdan çıkmaz.
   Model: MODNet (Apache-2.0). Çalıştırıcı: ONNX Runtime Web (MIT). Dosyaları kur.sh indirir. */
import * as ort from './ort.wasm.min.mjs';

const DOSYA=[['modnet.onnx',12984781],['ort-wasm-simd-threaded.wasm',14848852]],TOPLAM=DOSYA.reduce((t,d)=>t+d[1],0);
let oturum=null;

async function indir(){
  let inen=0,son=-1;
  return Promise.all(DOSYA.map(async([ad])=>{
    const y=await fetch(new URL(ad,import.meta.url));if(!y.ok)throw Error(ad+' '+y.status);
    const o=y.body.getReader(),p=[];let n=0;
    for(;;){const{done,value}=await o.read();if(done)break;p.push(value);n+=value.length;inen+=value.length;
      const yuzde=Math.min(99,Math.floor(inen/TOPLAM*100));if(yuzde!==son)postMessage({yuzde:son=yuzde})}
    const b=new Uint8Array(n);let i=0;for(const x of p){b.set(x,i);i+=x.length}return b}));
}
async function hazirla(){
  const[model,wasm]=await indir();
  ort.env.wasm.numThreads=1;ort.env.wasm.wasmBinary=wasm.buffer;
  ort.env.wasm.wasmPaths={mjs:new URL('ort-wasm-simd-threaded.mjs',import.meta.url).href};
  return ort.InferenceSession.create(model,{executionProviders:['wasm']});
}

/* Üçgen süzgeçli yeniden boyutlandırma (küçültürken de keskin ve kırılmasız). */
function boyutla(g,w,h,k,W,H){
  const agirlik=(n,N)=>{const o=n/N,r=Math.max(1,o);return Array.from({length:N},(_,i)=>{const m=(i+.5)*o-.5,a=Math.max(0,Math.ceil(m-r)),b=Math.min(n-1,Math.floor(m+r)),q=[];let t=0;for(let j=a;j<=b;j++){const z=Math.max(0,1-Math.abs(j-m)/r);q.push(z);t+=z}return[a,q.map(z=>z/t)]})};
  const X=agirlik(w,W),Y=agirlik(h,H),ara=new Float32Array(W*h*k),c=new Float32Array(W*H*k);
  for(let y=0;y<h;y++)for(let x=0;x<W;x++){const[a,q]=X[x];for(let j=0;j<q.length;j++)for(let z=0;z<k;z++)ara[(y*W+x)*k+z]+=g[(y*w+a+j)*k+z]*q[j]}
  for(let y=0;y<H;y++){const[a,q]=Y[y];for(let j=0;j<q.length;j++)for(let i=0;i<W*k;i++)c[y*W*k+i]+=ara[(a+j)*W*k+i]*q[j]}
  return c;
}
function kirp(g,w,k,[x,y,W,H]){const c=new g.constructor(W*H*k);for(let i=0;i<H;i++)c.set(g.subarray(((y+i)*w+x)*k,((y+i)*w+x+W)*k),i*W*k);return c}

/* Kısa kenar 512 (uzun kenar en çok 1024), 32'nin katı: MODNet'in eğitildiği ölçü. */
async function maske(rgb,w,h){
  const o=Math.min(512/Math.min(w,h),1024/Math.max(w,h)),W=Math.max(32,Math.round(w*o/32)*32),H=Math.max(32,Math.round(h*o/32)*32),k=boyutla(rgb,w,h,3,W,H),n=W*H,g=new Float32Array(n*3);
  for(let i=0;i<n;i++)for(let z=0;z<3;z++)g[z*n+i]=k[i*3+z]/127.5-1;
  const s=await oturum.run({[oturum.inputNames[0]]:new ort.Tensor('float32',g,[1,3,H,W])});
  return{a:temizle(s[oturum.outputNames[0]].data,W,H),W,H};
}
/* Ana kişiden kopuk küçük parçaları at (en büyüğün dörtte birinden küçükler). */
function temizle(m,w,h){
  const no=new Int32Array(w*h),alan=[0],yigin=new Int32Array(w*h);
  for(let s=0;s<w*h;s++){if(no[s]||m[s]<.12)continue;const id=alan.length;let t=0,u=1;yigin[0]=s;no[s]=id;
    while(u){const i=yigin[--u],x=i%w;if(m[i]>.5)t++;for(const j of[x?i-1:-1,x<w-1?i+1:-1,i-w,i+w])if(j>=0&&j<w*h&&!no[j]&&m[j]>=.12){no[j]=id;yigin[u++]=j}}
    alan.push(t)}
  const esik=Math.max(...alan)/4;return Float32Array.from(m,(v,i)=>alan[no[i]]>=esik&&no[i]?Math.min(1,Math.max(0,v)):0);
}
function kutu(m,w,h){let a=w,b=h,c=-1,d=-1;for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(m[y*w+x]>.5){if(x<a)a=x;if(x>c)c=x;if(y<b)b=y;if(y>d)d=y}return c<0?null:[a,b,c+1,d+1]}
function bulanik(g,w,h,r){
  const c=new Float32Array(g.length),e=new Float32Array(g.length);
  for(let y=0;y<h;y++){let t=0;for(let x=-r;x<w;x++){if(x+r<w)t+=g[y*w+x+r];if(x-r-1>=0)t-=g[y*w+x-r-1];if(x>=0)c[y*w+x]=t}}
  for(let x=0;x<w;x++){let t=0;for(let y=-r;y<h;y++){if(y+r<h)t+=c[(y+r)*w+x];if(y-r-1>=0)t-=c[(y-r-1)*w+x];if(y>=0)e[y*w+x]=t}}
  return e;
}

async function sil({rgba,w,h}){
  oturum??=await hazirla();postMessage({yuzde:100});
  let rgb=new Uint8Array(w*h*3);for(let i=0;i<w*h;i++)for(let z=0;z<3;z++)rgb[i*3+z]=rgba[i*4+z];
  const bas=performance.now();let m=await maske(rgb,w,h),b=kutu(m.a,m.W,m.H);
  if(!b||(b[2]-b[0])*(b[3]-b[1])<m.W*m.H*.01)return postMessage({bos:true});
  const sure=performance.now()-bas;
  // İkinci tur: kişiye yaklaş, kenarlar daha ayrıntılı çıksın. Yavaş cihazda atlanır.
  const ox=w/m.W,oy=h/m.H,py=(b[2]-b[0])*ox*.12+4,x0=Math.max(0,Math.floor(b[0]*ox-py)),y0=Math.max(0,Math.floor(b[1]*oy-py)),x1=Math.min(w,Math.ceil(b[2]*ox+py));
  const y1=Math.min(h,Math.ceil(b[3]*oy+py),y0+Math.ceil((x1-x0)*1.35));   // boydan fotoğrafta baş ve gövde yeter
  const W=x1-x0,H=y1-y0,ilk=boyutla(m.a,m.W,m.H,1,w,h),k1=kirp(ilk,w,1,[x0,y0,W,H]);rgb=kirp(rgb,w,3,[x0,y0,W,H]);
  let a=k1;
  if(W*H<w*h*.8&&sure<6000){const n=await maske(rgb,W,H),k2=boyutla(n.a,n.W,n.H,1,W,H);let t1=0,t2=0;for(let i=0;i<W*H;i++){t1+=k1[i];t2+=k2[i]}if(t2>t1*.85&&t2<t1*1.15)a=k2}
  // Kenarda kalan eski arka plan rengini kişinin yakın rengiyle değiştir.
  const ic=new Float32Array(W*H);for(let i=0;i<W*H;i++){a[i]=Math.min(1,Math.max(0,(a[i]-.1)/.82));ic[i]=a[i]>.97?1:0}
  const r=Math.max(3,Math.round(W/110)),pay=bulanik(ic,W,H,r),c=new Uint8ClampedArray(W*H*4);
  for(let z=0;z<3;z++){const g=new Float32Array(W*H);for(let i=0;i<W*H;i++)g[i]=rgb[i*3+z]*ic[i];const f=bulanik(g,W,H,r);
    for(let i=0;i<W*H;i++){const v=rgb[i*3+z],t=pay[i]>.5&&!ic[i]?1-a[i]*a[i]:0;c[i*4+z]=v+(t?(f[i]/pay[i]-v)*t:0)}}
  // Kişi fotoğrafın yan kenarında kesiliyorsa düz çizgi kalmasın, yumuşat.
  const pay2=W*.09,yan=x=>Math.min(x0===0?Math.min(1,(x+.5)/pay2):1,x1===w?Math.min(1,(W-x-.5)/pay2):1);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const s=yan(x),i=y*W+x;c[i*4+3]=a[i]*255*s*s*(3-2*s)}
  postMessage({rgba:c,w:W,h:H},[c.buffer]);
}
onmessage=e=>sil(e.data).catch(h=>postMessage({hata:String(h?.message||h)}));
