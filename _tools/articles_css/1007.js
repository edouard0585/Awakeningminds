(function(d){
addEventListener('DOMContentLoaded',function(){
d.querySelectorAll('p.lead,.inv-auteur div span').forEach(function(e){e.innerHTML=e.innerHTML.replace(/bien-être/g,'<span class="cs-nb">$&</span>')});
var c=d.querySelector('.cs-plan');if(!c)return;
d.querySelectorAll('.cs-pays .cs-txt a[href*="/therapeute/"]').forEach(function(a){
var v=c.querySelector('a[href="'+a.getAttribute('href')+'"]');if(!v)return;
[[a,v],[v,a]].forEach(function(p){
['mouseenter','focus'].forEach(function(t){p[0].addEventListener(t,function(){p[1].classList.add('on')})});
['mouseleave','blur'].forEach(function(t){p[0].addEventListener(t,function(){p[1].classList.remove('on')})});
});
});
if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
c.classList.add('pret');
var o=new IntersectionObserver(function(e){if(e[0].isIntersecting){c.classList.add('vu');o.disconnect()}},{threshold:.2});o.observe(c);
})})(document)
