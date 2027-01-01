(function(d,w,h){h.classList.add('jd-js');
addEventListener('DOMContentLoaded',function(){
var calme=matchMedia('(prefers-reduced-motion:reduce)').matches,P=Math.PI*2,C=['#D8902A','#B4601A','#8E241C','#E0A94C','#A5300F'],al=Math.random;
function vu(e,f,s){if(!w.IntersectionObserver){f(true);return}new IntersectionObserver(function(x){f(x[0].isIntersecting)},{threshold:s||0}).observe(e)}
var T=d.querySelector('.hero-photo');if(T&&!calme)[[62,20,13,0],[72,30,16,4],[57,40,15,8],[82,24,18,2],[66,12,17,11],[90,36,14,6]].forEach(function(a,n){var s=d.createElement('span');s.className='jd-tombe';s.setAttribute('aria-hidden','true');s.style.cssText='--x:'+a[0]+'%;--y:'+a[1]+'%;--d:'+a[2]+'s;--r:'+a[3]+'s;--l:clamp(8px,1.5vw,17px);--c:'+C[n%5];T.appendChild(s)});
var B=d.querySelector('.jd-balance');if(B){
var S=B.querySelector('.jd-scene'),f=S.querySelector('.fleau'),g=S.querySelector('.g'),r=S.querySelector('.d'),i=B.querySelector('input'),e=B.querySelector('.jd-etat'),M=JSON.parse(B.dataset.etats),a=0,v=0,but=0,tourne=0,touche=0;
function pose(){var c=Math.cos(a),s=Math.sin(a),k=S.clientWidth/1000;f.style.transform='rotate('+a+'rad)';[[g,-275],[r,275]].forEach(function(o){var x=o[1]*(c-1)-14.4*s,y=o[1]*s+14.4*(c-1);o[0].style.transform='translate('+(x*k).toFixed(2)+'px,'+(y*k).toFixed(2)+'px)'})}
function pas(){v+=(but-a)*.045;v*=.9;a+=v;pose();if(Math.abs(v)>.0002||Math.abs(but-a)>.0006)requestAnimationFrame(pas);else tourne=0}
function dit(){var x=+i.value,n=x<20?0:x<40?1:x<=60?2:x<=80?3:4;but=(x-50)/50*.27;if(e.textContent!==M[n])e.textContent=M[n];i.setAttribute('aria-valuetext',M[n]);if(calme){a=but;pose()}else if(!tourne){tourne=1;requestAnimationFrame(pas)}}
i.addEventListener('input',function(){touche=1;dit()});addEventListener('resize',pose);dit();
var fait=0;if(!calme)vu(S,function(o){if(!o||fait||touche)return;fait=1;v=.022;if(!tourne){tourne=1;requestAnimationFrame(pas)}},.5)}
var Z=d.querySelector('.jd-balai');if(Z){
var c=Z.querySelector('canvas'),x=c.getContext('2d'),b=Z.querySelector('.jd-go'),L=[],I=[],W=0,H=0,D=1,l=30,va=0,ici=0,px=null,py=0,mot=[b.textContent,b.dataset.autre],net=0;
function dessin(k){var o=d.createElement('canvas'),q=l*2*D,y;o.width=o.height=q;y=o.getContext('2d');y.translate(q/2,q/2);y.scale(D*l,D*l);y.fillStyle=C[k];y.beginPath();y.moveTo(-.5,0);y.bezierCurveTo(-.3,-.24,.1,-.32,.5,0);y.bezierCurveTo(.16,.28,-.28,.26,-.5,0);y.fill();y.strokeStyle='rgba(84,46,24,.9)';y.lineWidth=.035;y.lineCap='round';y.beginPath();y.moveTo(-.74,.05);y.quadraticCurveTo(-.3,-.02,.38,0);y.stroke();y.lineWidth=.02;[-.2,.02,.2].forEach(function(u){y.beginPath();y.moveTo(u,0);y.lineTo(u+.13,-.12);y.moveTo(u,0);y.lineTo(u+.13,.12);y.stroke()});return o}
function seme(chute){L=[];var n=Math.round(Math.min(330,W*H/(l*l)*1.35)),k,u;for(k=0;k<n;k++){u={x:al()*W,y:al()*H,a:al()*P,s:.72+al()*.6,c:k%5,u:0,v:0,w:0,h:chute?-H*(.3+al()*1.1):0};L.push(u)}net=0;b.textContent=mot[0]}
function peint(){x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,c.width,c.height);L.forEach(function(u){var q=u.s*D,co=Math.cos(u.a)*u.s,si=Math.sin(u.a)*u.s;x.setTransform(co,si,-si,co,u.x*D,(u.y+u.h)*D);x.drawImage(I[u.c],-l*D,-l*D)})}
function tour(){var bouge=0;L.forEach(function(u){if(u.h<0){u.h=Math.min(0,u.h+H*.014*(.6+u.s*.5));u.a+=.03;bouge=1}if(u.u||u.v||u.w){u.x+=u.u;u.y+=u.v;u.a+=u.w;u.u*=.9;u.v*=.9;u.w*=.92;if(Math.abs(u.u)+Math.abs(u.v)<.03)u.u=u.v=u.w=0;else bouge=1;var m=l*.2;if(u.x<-m)u.x=-m,u.u=0;if(u.x>W+m)u.x=W+m,u.u=0;if(u.y<-m)u.y=-m,u.v=0;if(u.y>H+m)u.y=H+m,u.v=0}});peint();if(bouge&&ici)requestAnimationFrame(tour);else va=0}
function part(){if(!va){va=1;requestAnimationFrame(tour)}}
function pousse(X,Y,dx,dy,R){L.forEach(function(u){var ex=u.x-X,ey=u.y-Y,q=Math.sqrt(ex*ex+ey*ey);if(q<R){var z=1-q/R;u.u+=dx*.42*z+ex/(q+1)*z*2.4;u.v+=dy*.42*z+ey/(q+1)*z*2.4;u.w+=(al()-.5)*.3*z}});part()}
function taille(){var z=c.getBoundingClientRect();if(!z.width||Math.abs(z.width-W)<2)return;W=z.width;H=z.height;D=Math.min(2,w.devicePixelRatio||1);c.width=Math.round(W*D);c.height=Math.round(H*D);l=Math.max(26,Math.min(44,W*.05));I=[0,1,2,3,4].map(dessin);seme(0);peint()}
c.addEventListener('pointermove',function(e){var z=c.getBoundingClientRect(),X=e.clientX-z.left,Y=e.clientY-z.top;if(px!==null)pousse(X,Y,X-px,Y-py,Math.max(46,W*.07));px=X;py=Y});
['pointerleave','pointerup','pointercancel'].forEach(function(n){c.addEventListener(n,function(){px=null})});
c.addEventListener('pointerdown',function(e){var z=c.getBoundingClientRect();px=e.clientX-z.left;py=e.clientY-z.top});
function balaie(){var n=0,N=calme?1:110;net=1;b.textContent=mot[1];if(calme){L.forEach(function(u){u.x=u.x<W/2?al()*W*.07:W-al()*W*.07});peint();return}
(function va2(){n++;var t=n/N,k=Math.floor(t*4),s=(t*4)%1,X=(k%2?1-s:s)*W*1.1-W*.05,Y=H*(.2+.2*k)+Math.sin(s*9)*H*.05;pousse(X,Y,(k%2?-1:1)*W*.045,(al()-.5)*6,Math.max(60,H*.24));L.forEach(function(u){var ex=(u.x-W/2)/(W*.43),ey=(u.y-H/2)/(H*.34);if(t>.35&&ex*ex+ey*ey<1){u.u+=(ex<0?-1:1)*W*.0016;u.v+=(ey<0?-1:1)*H*.0052;u.w+=(al()-.5)*.03}});if(n<N&&net)requestAnimationFrame(va2)})()}
b.addEventListener('click',function(){if(net){seme(!calme);if(calme)peint();else part()}else balaie()});
addEventListener('resize',taille);taille();vu(c,function(o){ici=o;if(o)part()})}
})})(document,window,document.documentElement)
