(function(d,w){if(!w.IntersectionObserver||!w.MutationObserver)return;
var L=[],fini=0,io=new IntersectionObserver(function(e){e.forEach(function(x){if(x.isIntersecting)rend(x.target)})},{rootMargin:'120px 0px'});
function rend(i){var v=i._v;if(!v)return;i._v=0;io.unobserve(i);if(i.getAttribute('src')!=v[2])return;if(v[1])i.setAttribute('srcset',v[1]);i.setAttribute('src',v[0])}
function tient(i){var s=i.getAttribute('src'),p;if(fini||i._v||i.getAttribute('loading')!='lazy'||!s||s.slice(0,5)=='data:'||i.parentNode.nodeName=='PICTURE')return;
p="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='"+(i.getAttribute('width')||1)+"' height='"+(i.getAttribute('height')||1)+"'/%3E";i._v=[s,i.getAttribute('srcset'),p];i.removeAttribute('srcset');i.setAttribute('src',p);L.push(i);io.observe(i)}
var mo=new MutationObserver(function(l){l.forEach(function(m){m.addedNodes.forEach(function(n){if(n.nodeName=='IMG')tient(n);else if(n.firstElementChild)n.querySelectorAll('img').forEach(tient)})})});
mo.observe(d,{childList:true,subtree:true});
function tout(){if(fini)return;fini=1;mo.disconnect();L.forEach(rend);L=[]}
d.addEventListener('DOMContentLoaded',function(){mo.disconnect();setTimeout(tout,4000)});w.addEventListener('load',function(){setTimeout(tout,60)});w.addEventListener('scroll',tout,{once:true,passive:true});w.addEventListener('beforeprint',tout)})(document,window)
