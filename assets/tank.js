/* The live tank at the top of the homepage's phone preview. It uses the app's
   own drawings (assets/tank-art.js) and shows one of five setups, moving on to
   the next one on each visit or tap. The setup's text lives in the page; the
   small inline script there picks the setup before the page paints. */
(()=>{
const SETUPS=[
 {look:'planted',type:'comm',fish:{neon:{n:10},harl:{n:6},cory:{n:5},gour:{n:1}}},
 {look:'blackwater',type:'betta',fish:{betta:{n:1},chili:{n:8},pygmy:{n:4}}},
 {look:'river',type:'gold',fish:{gold:{n:1},oranda:{n:1},ryukin:{n:1}}},
 {look:'lake',type:'mbuna',fish:{lab:{n:4},acei:{n:6},redz:{n:4}}},
 {look:'reef',type:'lps',fish:{oclown:{n:2},watchman:{n:1},gramma:{n:1},zoa:{n:1},torch:{n:1},hammer:{n:1},monti:{n:1},brain:{n:1},mush:{n:1}}}];
const A=window.TankArt,box=document.getElementById('demo'),cv=box&&box.querySelector('canvas');
if(!A||!cv)return;
const TAU=Math.PI*2,{SP}=A,cx=cv.getContext('2d');
const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
let W=0,H=0,bg=null,pods=[],set=null,on=false,raf=0,lastT=0;

function pick(i){set=SETUPS[i]||SETUPS[0];const n=[];
 for(const k in set.fish)for(let j=0;j<set.fish[k].n;j++)n.push({k,i:j,x:Math.random(),y:Math.max(SP[k].y,.4),by:Math.max(SP[k].y,.4),vx:.02,vy:0,f:1,a:Math.random()*TAU});
 let j=0;for(const p of n)if(SP[p.k].coral||SP[p.k].anem){const u=(j++*.382+.07)%1;p.x=p.hx=u<.5?.06+u*.5:.58+(u-.5)*.72;p.y=p.hy=.74+(j%3)*.05;p.st=1}
 pods=n;scene();if(still||!on)settle()}
function scene(){const r=Math.min(2,devicePixelRatio||1);W=cv.clientWidth;H=cv.clientHeight;if(!W||!H)return;
 cv.width=Math.round(W*r);cv.height=Math.round(H*r);bg=document.createElement('canvas');bg.width=cv.width;bg.height=cv.height;
 const c=bg.getContext('2d');c.scale(r,r);A.drawBg(c,W,H,set.look)}
/* swimming, as in the app, kept below the labels at the top */
function swim(dt,t){for(const p of pods){const s=SP[p.k];if(p.st)continue;const q=p.k.charCodeAt(0),bot=s.y>.8,sp=s.solo?.55:1;
 const gx=.5+.36*Math.sin(t*.11*sp+q)+(s.solo?0:.11*Math.sin(p.i*2.4)+.05*Math.sin(t*.5+p.a)),gy=p.by+(bot?.025*Math.sin(p.i*3):.07*Math.sin(t*.17+q)+.085*Math.cos(p.i*2.4)+.02*Math.sin(t*.8+p.a));
 p.vx+=((gx-p.x)*.3-p.vx)*Math.min(1,dt*1.6);p.vy+=((gy-p.y)*.5-p.vy)*Math.min(1,dt*1.6);p.x+=p.vx*dt*1.6;p.y+=p.vy*dt*1.6;p.x=Math.max(.04,Math.min(.96,p.x));
 const want=p.vx>0?1:-1;if(Math.abs(p.vx)>.006)p.f+=(want-p.f)*Math.min(1,dt*6)}}
function paint(t){if(!bg)return;cx.setTransform(1,0,0,1,0,0);cx.drawImage(bg,0,0);const r=cv.width/W;cx.scale(r,r);const sway=still?0:t;
 const keep=A.keepWeed(set.look,set.type),weed=w=>A.drawWeed(cx,W,H,w,sway);A.weeds.slice(0,22).filter(keep).forEach(weed);
 const cmw=Math.min(W/60*(W<500?1.9:1.2),H/16)*.8; // a bit smaller than in the app, so the labels stay clear
 for(const p of [...pods].sort((a,b)=>(b.st|0)-(a.st|0))){const cm=p.st?Math.min(9,SP[p.k].cm):SP[p.k].cm,L=(cm<6?cm:6+(cm-6)*.5)*cmw/100;
  cx.save();cx.translate(p.x*W,p.y*H);cx.rotate(Math.max(-.35,Math.min(.35,p.vy*2))*Math.sign(p.f));cx.scale(L*(Math.abs(p.f)<.15?.15*Math.sign(p.f||1):p.f),L);
  A.draw(cx,p.k,still?0:Math.sin(t*(p.st?1.2:p.k=='betta'||p.k=='gour'?4:9)+p.a));cx.restore()}
 A.weeds.slice(22).filter((w,i)=>keep(w,i+22)).forEach(weed);if(A.SHADE[set.look]){cx.fillStyle=A.SHADE[set.look];cx.fillRect(0,0,W,H)}
 cx.strokeStyle='#ffffff88';cx.lineWidth=1.3;for(const[a,b]of A.bub){const u=((still?0:t*.11)+b)%1;cx.beginPath();cx.arc(W*.93+Math.sin(u*14+a*9)*7,H*(.88-u*.86),2+a*4,0,TAU);cx.stroke()}}
function settle(){for(let i=0;i<240;i++)swim(.05,40+i*.05);paint(0)}
function loop(ms){const t=ms/1000,dt=Math.min(.05,t-lastT);lastT=t;swim(dt,t);paint(t);raf=on?requestAnimationFrame(loop):0}
/* only animate while the tank is on screen and the tab is open */
function run(want){want=want&&!still&&!document.hidden;if(want==on)return;on=want;if(on&&!raf)raf=requestAnimationFrame(loop)}
let seen=false;
if('IntersectionObserver'in window)new IntersectionObserver(es=>{seen=es[es.length-1].isIntersecting;run(seen)}).observe(cv);else seen=true;
document.addEventListener('visibilitychange',()=>run(seen));
new ResizeObserver(()=>{if(cv.clientWidth!=W||cv.clientHeight!=H){scene();if(!on)paint(0)}}).observe(cv);
box.querySelector('.tank-next').addEventListener('click',()=>{const i=(+box.dataset.setup+1)%SETUPS.length;box.dataset.setup=i;try{localStorage.setItem('ftc-tank',i)}catch(e){}pick(i)});
pick(+box.dataset.setup||0);run(seen);
})();
