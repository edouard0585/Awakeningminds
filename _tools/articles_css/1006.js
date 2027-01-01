(function(d,w,h){h.classList.add('am-js');
addEventListener('DOMContentLoaded',function(){
var calme=matchMedia('(prefers-reduced-motion:reduce)').matches,P=Math.PI*2;
function vu(e,f){if(!w.IntersectionObserver){f();return}var o=new IntersectionObserver(function(x){if(x[0].isIntersecting){o.disconnect();f()}},{threshold:.45});o.observe(e)}
var A=d.querySelector('.am-trait');if(A){
var c=A.querySelector('canvas'),x=c.getContext('2d'),r=A.querySelector('input'),e=A.querySelector('.am-etat'),S=[],i,N=84,touche=0,g=7;
function al(){g=(g*16807)%2147483647;return g/2147483647}
for(i=0;i<N;i++)S.push({u:(i+.5)/N*2-1+(al()-.5)/N,a:al()*P,b:al()*P,c:al()*P,f:.9+al()*.7,k:2.3+al()*2,q:al()});
function trace(s){var W=c.width,H=c.height,T=4*P,R1=H*(.31+.155*s),R0=R1*Math.pow(.07,s),M=520,n,j,t,o,R,l,X,Y,m,b,k=Math.log(R1/R0)/T,y=s*s*(3-2*s);
x.clearRect(0,0,W,H);x.lineCap='round';x.lineJoin='round';
x.strokeStyle='rgb('+Math.round(26+122*y)+','+Math.round(26+4*y)+','+Math.round(30-4*y)+')';
for(n=0;n<N;n++){b=S[n];x.beginPath();m=0;x.globalAlpha=.62+.38*b.q;x.lineWidth=H*(.0011+.0009*b.q)*(1+.2*s);
for(j=0;j<=M;j++){t=j/M*T;o=-1.9+t;R=R0*Math.exp(k*t)*(1+(1-.75*s)*(.017*Math.sin(t*.83+.4)+.013*Math.sin(t*.37+2)));l=H*(.034-.012*s+.022*s*t/T)*Math.min(1,.25+j/14)*(s?1-s*.25*Math.pow(t/T,6):1);
var enc=1.75-(.25+1.15*s)*t/T-Math.pow(Math.abs(b.u),6)*.5+.34*Math.sin(t*b.f+b.a)+.26*Math.sin(t*b.k+b.b)+(j>M-26?(M-26-j)*.05:0);
if(enc<.42){m=0;continue}
R+=b.u*l*.5;X=W/2+R*Math.cos(o);Y=H/2+R*Math.sin(o)*.97;
if(m)x.lineTo(X,Y);else{x.moveTo(X,Y);m=1}}
x.stroke()}x.globalAlpha=1}
function dit(v){var q=v<16?'Going around in circles':v<66?'A little chaos':'An expanding spiral';if(e.textContent!==q)e.textContent=q;r.setAttribute('aria-valuetext',q);r.style.setProperty('--v',v+'%')}
function va(){var v=+r.value;trace(v/100);dit(v)}
function taille(){var L=c.getBoundingClientRect().width;if(!L)return;var D=Math.min(2,w.devicePixelRatio||1);c.width=Math.round(L*D);c.height=Math.round(L*D*.75);va()}
r.addEventListener('input',function(){touche=1;va()});addEventListener('resize',taille);taille();
if(!calme)vu(c,function(){var t0=0;function pas(t){if(touche)return;t0=t0||t;var z=Math.min(1,(t-t0)/2600);z=z*z*(3-2*z);r.value=Math.round(z*100);va();if(z<1)requestAnimationFrame(pas)}setTimeout(function(){requestAnimationFrame(pas)},500)})}
var B=d.querySelector('.am-unique');if(B){
var NS='http://www.w3.org/2000/svg',z=B.querySelector('.am-rosace'),mots=B.querySelector('.am-mots'),V=d.createElementNS(NS,'svg'),
I=[['Upbringing',6,17,13,13],['Education',12,46,11,13],['Family',12,75,16,14],['Society',18,104,15,13],['Culture',24,132,14,13],['Beliefs',24,160,17,13],['Experiences',36,186,13,11]],
F=[0,5,2,4,6,8,7],C=['#F3DFAE','#E9AE4E','#E07A55','#A9C48C','#8FB0D8','#F0C873','#E9DCC0'];
function rd(x,y,q){return 'M'+(x-q)+' '+y+'a'+q+' '+q+' 0 1 0 '+2*q+' 0a'+q+' '+q+' 0 1 0 '+-2*q+' 0Z'}
var G=[function(a,b){return 'M0 '+b+'C'+-a+' '+b*.2+' '+-a*.7+' '+-b*.5+' 0 '+-b+'C'+a*.7+' '+-b*.5+' '+a+' '+b*.2+' 0 '+b+'Z'},
function(a,b){return rd(0,0,Math.min(a,b)*.8)+rd(0,0,Math.min(a,b)*.3)},
function(a,b){return 'M0 '+-b+'L'+a*.72+' 0L0 '+b+'L'+-a*.72+' 0ZM0 '+-b*.45+'L'+a*.32+' 0L0 '+b*.45+'L'+-a*.32+' 0Z'},
function(a,b){return 'M'+-a*.9+' '+b*.85+'L0 '+-b*.95+'L'+a*.9+' '+b*.85+'ZM'+-a*.4+' '+b*.5+'L0 '+-b*.25+'L'+a*.4+' '+b*.5+'Z'},
function(a,b){return 'M'+-a*1.2+' '+b*.8+'C'+-a*1.1+' '+-b*1.1+' '+a*1.1+' '+-b*1.1+' '+a*1.2+' '+b*.8+'M'+-a*.62+' '+b*.8+'C'+-a*.6+' '+-b*.3+' '+a*.6+' '+-b*.3+' '+a*.62+' '+b*.8},
function(a,b){return rd(0,b*.62,b*.28)+rd(0,-b*.05,b*.22)+rd(0,-b*.62,b*.15)},
function(a,b){return 'M0 '+b+'C'+-a*.55+' '+b*.1+' '+-a*.4+' '+-b*.6+' 0 '+-b+'C'+a*.4+' '+-b*.6+' '+a*.55+' '+b*.1+' 0 '+b+'M0 '+b+'C'+-a*1.1+' '+b*.7+' '+-a*1.15+' 0 '+-a*.85+' '+-b*.5+'M0 '+b+'C'+a*1.1+' '+b*.7+' '+a*1.15+' 0 '+a*.85+' '+-b*.5},
function(a,b){return 'M0 '+b+'C'+-a*.5+' '+b*.2+' '+-a*.75+' '+-b*.95+' 0 '+-b*.95+'C'+a*.75+' '+-b*.95+' '+a*.5+' '+b*.2+' 0 '+b+'Z'+rd(0,-b*.45,b*.2)},
function(a,b){return 'M0 '+b+'V'+-b*.2+'M0 '+b*.45+'C'+-a*.9+' '+b*.4+' '+-a*.85+' '+-b*.3+' '+-a*.8+' '+-b*.4+'C'+-a*.3+' '+-b*.4+' 0 0 0 '+b*.45+'M0 '+b*.45+'C'+a*.9+' '+b*.4+' '+a*.85+' '+-b*.3+' '+a*.8+' '+-b*.4+'C'+a*.3+' '+-b*.4+' 0 0 0 '+b*.45+rd(0,-b*.62,b*.26)},
function(a,b){return 'M'+-a*1.25+' 0C'+-a*.6+' '+-b*1.25+' '+a*.6+' '+b*1.25+' '+a*1.25+' 0'+rd(-a*.45,b*.55,b*.13)+rd(a*.45,-b*.55,b*.13)},
function(a,b){return 'M0 '+-b+'Q'+a*.12+' '+-b*.12+' '+a*.85+' 0Q'+a*.12+' '+b*.12+' 0 '+b+'Q'+-a*.12+' '+b*.12+' '+-a*.85+' 0Q'+-a*.12+' '+-b*.12+' 0 '+-b+'Z'},
function(a,b){var s='M0 0',q,t;for(q=1;q<=26;q++){t=q/26;s+='L'+(Math.cos(t*10.6)*t*Math.min(a,b)*.95).toFixed(1)+' '+(Math.sin(t*10.6)*t*b*.95).toFixed(1)}return s}];
V.setAttribute('viewBox','-206 -206 412 412');z.appendChild(V);
I.forEach(function(a,n){var o=d.createElementNS(NS,'circle'),b=d.createElement('button');if(n){o.setAttribute('r',a[2]-14.5);V.appendChild(o)}a.g=d.createElementNS(NS,'g');a.g.style.color=C[n];V.appendChild(a.g);dessine(n);
b.type='button';b.textContent=a[0];b.style.setProperty('--c',C[n]);b.addEventListener('click',function(){change(n)});mots.appendChild(b)});
var der=d.createElementNS(NS,'circle');der.setAttribute('r',203);V.appendChild(der);
function dessine(n){var a=I[n],s='',q,p=G[F[n]](a[3],a[4]);for(q=0;q<a[1];q++)s+='<path transform="rotate('+(q*360/a[1]+(n%2?180/a[1]:0))+') translate(0 '+-a[2]+')" d="'+p+'"/>';a.g.innerHTML=s}
function change(n){F[n]=(F[n]+1+Math.floor(Math.random()*11))%12;dessine(n);if(calme)return;a=I[n].g;a.classList.remove('neuf');a.getBoundingClientRect();a.classList.add('neuf')}var a;
B.querySelector('.am-go').addEventListener('click',function(){I.forEach(function(x,n){setTimeout(function(){change(n)},calme?0:n*90)})})}
})})(document,window,document.documentElement)
