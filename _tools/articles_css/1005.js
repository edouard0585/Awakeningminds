(function(d,h){
function a(){h.classList.remove('hs-attend')}h.classList.add('hs-attend');addEventListener('load',a);addEventListener('scroll',a,{once:true,passive:true});setTimeout(a,5000);
addEventListener('DOMContentLoaded',function(){
var s=d.querySelector('.hs-respire');if(!s)return;
var q=function(x){return s.querySelector(x)},b=q('.hs-go'),m=q('.hs-mot'),t=q('.hs-temps'),r=q('.t'),p=s.querySelectorAll('.hs-pts i'),calme=matchMedia('(prefers-reduced-motion:reduce)').matches,D=180,e=0,av=0,va=0,ph=-1,n=-1;
function dit(x){if(m.textContent!==x)m.textContent=x}
function dessin(){var c=e%10,i=c<5,f=(i?c:c-5)/5,k=Math.floor(c%5)+1,o=(1-Math.cos(Math.PI*f))/2,g=Math.ceil(D-e);
if(!calme)s.style.setProperty('--o',(i?o:1-o).toFixed(4));
r.style.strokeDashoffset=(100-e/D*100).toFixed(2);
if((i?1:0)!==ph){ph=i?1:0;dit(i?'Inspirez par le nez':'Expirez par la bouche');s.dataset.phase=i?'in':'ex'}
if(k!==n){n=k;p.forEach(function(y,j){y.className=(i?j<k:j<6-k)?'on':''})}
var z=Math.floor(g/60)+':'+('0'+g%60).slice(-2);if(t.textContent!==z)t.textContent=z}
function tour(x){if(!va)return;if(av)e+=Math.min(.5,(x-av)/1000);av=x;if(e>=D){fin();return}dessin();requestAnimationFrame(tour)}
function fin(){va=0;e=0;ph=n=-1;s.classList.remove('va');s.style.setProperty('--o',1);delete s.dataset.phase;r.style.strokeDashoffset=0;p.forEach(function(y){y.className='on'});t.textContent='0:00';dit('Voilà. Fermez les yeux, la méditation peut commencer.');b.textContent='Recommencer'}
b.addEventListener('click',function(){if(va){va=0;s.classList.remove('va');b.textContent='Reprendre';return}va=1;av=0;s.classList.add('va');b.textContent='Pause';requestAnimationFrame(tour)});
})})(document,document.documentElement)
