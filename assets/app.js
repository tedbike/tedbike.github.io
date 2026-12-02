(function(){
function ev(n,p){try{if(window.gtag)gtag('event',n,Object.assign({page_path:location.pathname},p||{}))}catch(e){}}
document.addEventListener('click',function(e){var a=e.target.closest('a,button');if(!a)return;var h=a.getAttribute('href')||'',d=a.getAttribute('data-evt');
 if(d){ev(d,{link_text:(a.textContent||'').trim().slice(0,40)});return}
 if(h.indexOf('tel:')==0)ev('click_phone');else if(h.indexOf('facebook.com')>-1||h.indexOf('m.me/')>-1)ev('click_facebook');else if(h.indexOf('google.com/maps')>-1||h.indexOf('maps.app.goo.gl')>-1)ev('click_map')});
/* news banner */
var w=document.querySelector('.nws');
if(w){var dots=document.querySelectorAll('.nwd i'),n=w.children.length,t=null,hold=false;
 var cur=function(){return Math.round(w.scrollLeft/w.clientWidth)};
 var mark=function(){var k=cur();for(var i=0;i<dots.length;i++)dots[i].className=i==k?'on':''};
 w.addEventListener('scroll',function(){clearTimeout(w._t);w._t=setTimeout(mark,60)});
 if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)&&n>1){
  var go=function(k){w.scrollTo({left:k*w.clientWidth,behavior:'smooth'})};
  var start=function(){stop();t=setInterval(function(){if(!hold&&!document.hidden)go((cur()+1)%n)},5000)};
  var stop=function(){if(t)clearInterval(t);t=null};
  ['mouseenter','touchstart','focusin'].forEach(function(e){w.addEventListener(e,function(){hold=true},{passive:true})});
  ['mouseleave','touchend','touchcancel','focusout'].forEach(function(e){w.addEventListener(e,function(){hold=false;start()},{passive:true})});start()}}
/* galleries */
document.querySelectorAll('.gl').forEach(function(g){var s=g.querySelector('.gls'),k=s.children.length,c=g.querySelector('.gc'),cap=g.parentNode.querySelector('.gcap'),th=g.parentNode.querySelectorAll('.thumbs button');
 var cur=function(){return Math.round(s.scrollLeft/s.clientWidth)};
 var upd=function(){var i=cur();if(c)c.textContent=(i+1)+' / '+k;if(cap){var f=s.children[i].querySelector('figcaption');cap.textContent=f?f.textContent:''}th.forEach(function(b,j){b.setAttribute('aria-current',j==i)});
  var p=g.querySelector('.gb.p'),n=g.querySelector('.gb.n');if(p)p.style.visibility=i==0?'hidden':'visible';if(n)n.style.visibility=i==k-1?'hidden':'visible'};
 var go=function(i){s.scrollTo({left:Math.max(0,Math.min(k-1,i))*s.clientWidth,behavior:'smooth'})};
 var p=g.querySelector('.gb.p'),n=g.querySelector('.gb.n');if(p)p.onclick=function(){go(cur()-1)};if(n)n.onclick=function(){go(cur()+1)};
 th.forEach(function(b,j){b.onclick=function(){go(j)}});
 s.addEventListener('scroll',function(){clearTimeout(s._t);s._t=setTimeout(upd,60)});if(k<2){var b=g.querySelectorAll('.gb');b.forEach(function(x){x.hidden=true});if(c)c.hidden=true}upd()});
/* colour chips */
document.querySelectorAll('.cols').forEach(function(c){var s=document.querySelector('.gls');if(!s)return;var bs=c.querySelectorAll('button');
 bs.forEach(function(b){b.onclick=function(){s.scrollTo({left:(+b.dataset.i)*s.clientWidth,behavior:'smooth'})}});
 s.addEventListener('scroll',function(){clearTimeout(s._c);s._c=setTimeout(function(){var i=Math.round(s.scrollLeft/s.clientWidth),cur=0;bs.forEach(function(b,j){if(+b.dataset.i<=i)cur=j});bs.forEach(function(b,j){b.setAttribute('aria-pressed',j==cur)})},80)})});
})();
/* close mobile menu after tapping a link */
document.querySelectorAll(".mm nav a").forEach(function(a){a.addEventListener("click",function(){var d=a.closest("details");if(d)d.removeAttribute("open")})});
/* mobile menu: only one group open at a time */
document.querySelectorAll(".mm nav details.mg").forEach(function(d){d.addEventListener("toggle",function(){if(d.open)document.querySelectorAll(".mm nav details.mg").forEach(function(o){if(o!==d)o.removeAttribute("open")})})});
document.querySelectorAll(".mm").forEach(function(m){m.addEventListener("toggle",function(){if(!m.open)m.querySelectorAll("nav details").forEach(function(d){d.removeAttribute("open")})})});
