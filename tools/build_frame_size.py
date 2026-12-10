# 產生 calculators/frame-size/index.html（尺寸推估器）。車款資料在 DATA，只能用品牌官方資料。執行：python3 tools/build_frame_size.py
import re,json,os
R=__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))+"/"
t=open(R+"calculators/tire-pressure/index.html",encoding="utf-8").read()
TITLE="公路車尺寸推估器｜依身高、跨高推估 Colnago、Wilier、Pinarello、Cannondale 車架尺寸"
DESC="輸入身高與跨下長度，依各品牌官方尺寸表與官方幾何（stack／reach）推估 Colnago、Wilier、Pinarello、Cannondale 車款的初步尺寸範圍，並估算參考座墊高度。精準尺寸請預約 Fitting。"
URL="https://tedbike.com.tw/calculators/frame-size/"
CT=[[155,68,"420"],[158,70,"420"],[161,72,"420"],[164,73,"455"],[167,75,"455"],[170,77,"455"],[172,79,"485"],[174,81,"485"],[176,83,"485"],[178,85,"510"],[180,86,"510"],[182,87,"530"],[184,88,"530"],[186,89,"530"],[188,90,"550"],[190,91,"550"],[192,92,"570"],[194,93,"570"],[196,94,"570"]]
YT=[[r[0],r[1],s] for r,s in zip(CT,["XS"]*3+["S"]*3+["M"]*3+["L"]*4+["XL"]*6)]
DATA={
 "models":[
  {"id":"y1rs","brand":"Colnago","name":"Colnago Y1Rs","type":"chart","chart":YT,"geo":{"XS":[495,368],"S":[520,377],"M":[540,386],"L":[565,395],"XL":[590,404]},"src":"Colnago 官方尺寸表"},
  {"id":"v5rs","brand":"Colnago","name":"Colnago V5Rs／C72","type":"chart","chart":CT,"src":"Colnago 官方尺寸表（V5Rs、C72 Road 共用）"},
  {"id":"filante","brand":"Wilier","name":"Wilier Filante SLR ID2","type":"geo","geo":{"XS":[505,373.5],"S":[523,380],"M":[541,386.5],"L":[559,393],"XL":[577,400],"XXL":[595,408]},"src":"Wilier 官方幾何表"},
  {"id":"dogmaf","brand":"Pinarello","name":"Pinarello Dogma F","type":"geo","geo":{"43":[502,351.5],"46.5":[517.3,365.4],"50":[525.2,372.2],"51.5":[532.1,378.2],"53":[542.4,383.3],"54":[551,385.3],"55":[561.5,389.2],"56":[570.1,390.8],"57.5":[584.8,396.7],"59.5":[613.2,393.4],"62":[651.6,410]},"src":"Pinarello 官方幾何表"},
  {"id":"evo","brand":"Cannondale","name":"Cannondale SuperSix EVO","type":"range","range":[["44",144,154],["48",152,162],["50",157,167],["52",165,175],["54",170,180],["56",177,185],["58",182,193],["61",190,200]],"geo":{"44":[495,373],"48":[508,376],"50":[520,379],"52":[532,383],"54":[545,387],"56":[565,393],"58":[585,398],"61":[615,406]},"src":"Cannondale 官方建議身高"}
 ]
}
body='''<section class="pgh"><nav class="crumb" aria-label="麵包屑"><a href="/">首頁</a><span>›</span><a href="/services/">服務</a><span>›</span>工具<span>›</span>尺寸推估器</nav><h1>公路車尺寸推估器</h1><p class="lead">輸入身高與跨下長度，依各品牌官方資料，推估鐵德鐵馬經銷競賽車款的初步尺寸範圍。</p></section>
<article class="art"><div class="in">
<style>
.tp{display:grid;gap:16px;margin:8px 0 22px}
.tp label{display:block;font-weight:700;color:var(--nv);font-size:15px;margin-bottom:6px}
.tp .row{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.tp input,.tp select{width:100%;font:inherit;font-size:17px;padding:12px;border:1px solid var(--ln);background:#fff;color:var(--nv);border-radius:0;-webkit-appearance:none;appearance:none}
.tp .hint{font-size:12.5px;color:#6B7378;margin-top:4px;line-height:1.5}
.fsh{background:var(--nv);color:#F3F0E9;padding:18px 20px;margin:0 0 14px;display:grid;grid-template-columns:1fr 1fr;gap:10px;text-align:center}
.fsh .k{font-size:12.5px;letter-spacing:.1em;color:#B78B58;font-weight:700}.fsh .v{font-size:30px;font-weight:700;line-height:1.2}.fsh .v small{font-size:14px;font-weight:400;margin-left:3px}
.fsl{list-style:none;margin:0 0 10px;padding:0;border-top:1px solid var(--ln)}
.fsl li{padding:14px 0;border-bottom:1px solid var(--ln);display:grid;grid-template-columns:1fr auto;gap:2px 12px;align-items:baseline}
.fsl .n{font-weight:700;color:var(--nv);font-size:15.5px}.fsl .n small{display:block;font-weight:400;font-size:12.5px;color:#B78B58;letter-spacing:.06em}
.fsl .s{font-size:24px;font-weight:700;color:var(--nv);text-align:right;white-space:nowrap}.fsl .s em{font-style:normal;font-size:14px;font-weight:400;color:#6B7378}
.fsl .d{grid-column:1/-1;font-size:12.5px;color:#6B7378;line-height:1.6}
.fsw{border-left:3px solid #C0392B;background:#FBEDEA;color:#7A2418;padding:10px 14px;font-size:14px;margin:10px 0;display:none}
</style>
<form class="tp" onsubmit="return false"><div class="row"><div><label for="ht">身高（cm）</label><input id="ht" type="number" inputmode="decimal" min="145" max="205" step="0.5" value="175"></div>
<div><label for="ins">跨下長度（cm）</label><input id="ins" type="number" inputmode="decimal" min="60" max="105" step="0.5" value="82"><div class="hint">赤腳靠牆，書本夾在胯下往上頂，量書本上緣到地面</div></div></div></form>
<div class="fsh" aria-live="polite"><div><div class="k">參考座墊高度</div><div class="v"><span id="sh">–</span><small>cm</small></div></div><div><div class="k">腿長比例</div><div class="v"><span id="lr">–</span><small>%</small></div></div></div>
<div class="fsw" id="fw"></div>
<ul class="fsl" id="fl" aria-live="polite"></ul>
<p style="font-size:13.5px;color:#6B7378;margin:0 0 10px">Wilier Rapida、Pinarello New Dogma X 屬於耐力幾何，品牌未公布身高對照表，無法用同樣方式推估，請來店量測後再建議尺寸。</p>
<div style="border:1px solid var(--ln);background:#fff;padding:14px 16px;margin:14px 0 6px;font-size:14px;line-height:1.75"><b>⚠️ 免責聲明</b><br>本工具的結果只是依身高與跨下長度推估的<b>初步尺寸範圍</b>，不是購車建議。手臂與軀幹長度、柔軟度、騎乘目標與習慣，都會影響適合的尺寸；一體把車款更難事後調整。各品牌官方資料若有更新，以官方最新資料為準。購買前請先預約 Fitting，由專業人員實際量測後再決定。鐵德鐵馬不對依本工具結果購買車架所造成的任何損失負責。</div>
<div class="bt"><a class="btn cu" href="/fitting/" data-evt="fitting_inquiry">預約 Fitting，確認真正尺寸</a><a class="btn" href="tel:0916026267">電話詢問 0916-026267</a></div>

<h2>怎麼推估的</h2>
<ul class="ft2"><li><b>Colnago</b>：直接對照 Colnago 官方尺寸表（身高、跨下長度對應尺寸）。身高與跨下長度對到不同尺寸時，兩個都列出。</li><li><b>Cannondale</b>：對照 Cannondale 官方各尺寸的建議身高範圍，身高落在兩個尺寸重疊區時，兩個都列出。</li><li><b>Wilier Filante SLR ID2、Pinarello Dogma F</b>：這兩個品牌沒有公布官方身高對照表。本工具先查出同身高騎士在 Cannondale、Colnago 官方建議尺寸的車架 stack（高度）與 reach（長度），再找出 Wilier、Pinarello 官方幾何表中最接近的尺寸；以 stack 為主，reach 可由龍頭長度調整，比重較低。</li><li><b>參考座墊高度</b>：跨下長度 × 0.883，從五通中心量到座墊頂部（LeMond 公式），結果與 Colnago 官方表的座墊高度相近。</li><li><b>腿長比例</b>：跨下長度 ÷ 身高。一般約 45～47%；比例明顯偏高或偏低時，表示上半身與腿的比例和一般人不同，更需要實際量測。</li></ul>
<p>想了解 stack、reach 與尺寸怎麼選，可以看 <a href="/articles/road-bike-frame-size/" style="text-decoration:underline">公路車車架尺寸怎麼選？不能只看身高</a>。</p>
<p class="src">資料來源：Colnago、Wilier、Pinarello、Cannondale 官方網站之尺寸表與幾何表（2026 年資料）。</p>
</div></article>
<script>
(function(){
var D=__DATA__;
var $=function(i){return document.getElementById(i)};
// 參考值：同身高在 Cannondale、Colnago Y1Rs 官方建議尺寸的 stack／reach 平均
function target(h){var c=D.models.filter(function(m){return m.id==='evo'})[0],y=D.models.filter(function(m){return m.id==='y1rs'})[0],pts=[];
 c.range.forEach(function(r){if(h>=r[1]&&h<=r[2])pts.push(c.geo[r[0]])});
 if(!pts.length){var r=c.range.reduce(function(p,q){return Math.abs((q[1]+q[2])/2-h)<Math.abs((p[1]+p[2])/2-h)?q:p});pts.push(c.geo[r[0]])}
 near(y.chart,0,Math.min(Math.max(h,155),196)).forEach(function(s){pts.push(y.geo[s])});
 var a=[0,0];pts.forEach(function(g){a[0]+=g[0]/pts.length;a[1]+=g[1]/pts.length});return a}
function near(chart,i,v){var best=1e9,out=[];chart.forEach(function(r){var d=Math.abs(r[i]-v);if(d<best-1e-9){best=d;out=[r[2]]}else if(Math.abs(d-best)<1e-9&&out.indexOf(r[2])<0)out.push(r[2])});return out}
function uniq(a){return a.filter(function(x,i){return a.indexOf(x)===i})}
function calc(){
 var h=parseFloat($('ht').value),ins=parseFloat($('ins').value),w=$('fw'),L=$('fl'),msg=[];
 if(!(h>=145&&h<=205&&ins>=60&&ins<=105)){w.style.display='block';w.textContent='請輸入合理的數值：身高 145～205 cm、跨下長度 60～105 cm。';L.innerHTML='';$('sh').textContent='–';$('lr').textContent='–';return}
 var ratio=ins/h*100;$('sh').textContent=(ins*0.883).toFixed(1);$('lr').textContent=ratio.toFixed(1);
 if(ratio<42||ratio>50)msg.push('腿長比例（'+ratio.toFixed(1)+'%）和一般人差異較大，請再確認跨下長度的量法；如果數字正確，代表更需要實際 Fitting 來決定尺寸。');
 if(h<155||h>196)msg.push('身高超出部分品牌官方尺寸表的範圍，結果僅供參考。');
 var T=target(h),ts=T[0],tr=T[1],html='';
 D.models.forEach(function(m){
  var sizes=[],basis='';
  if(m.type==='chart'){
   var a=near(m.chart,0,Math.min(Math.max(h,155),196)),b=near(m.chart,1,Math.min(Math.max(ins,68),94));sizes=uniq(a.concat(b));
   basis=m.src+'：身高對應 '+a.join('／')+(b.join()!==a.join()?'，跨下長度對應 '+b.join('／'):'，跨下長度對應相同尺寸');
  }else if(m.type==='range'){
   m.range.forEach(function(r){if(h>=r[1]&&h<=r[2])sizes.push(r[0])});
   if(!sizes.length){var r=m.range.reduce(function(p,c){return Math.abs((c[1]+c[2])/2-h)<Math.abs((p[1]+p[2])/2-h)?c:p});sizes=[r[0]]}
   basis=m.src+'：'+sizes.map(function(s){var r=m.range.filter(function(x){return x[0]===s})[0];return s+' 號建議 '+r[1]+'～'+r[2]+' cm'}).join('、');
  }else{
   var ks=Object.keys(m.geo).map(function(k){var g=m.geo[k];return [k,Math.sqrt(Math.pow(g[0]-ts,2)+Math.pow((g[1]-tr)*0.5,2))]}).sort(function(x,y){return x[1]-y[1]});
   sizes=[ks[0][0]];if(ks[1][1]-ks[0][1]<6)sizes.push(ks[1][0]);
   basis=m.src+'對照（官方未公布身高表）：'+sizes.map(function(s){return s+' 號 stack '+m.geo[s][0]+'／reach '+m.geo[s][1]}).join('、');
  }
  html+='<li><span class="n"><small>'+m.brand.toUpperCase()+'</small>'+m.name+'</span><span class="s">'+sizes[0]+(sizes.length>1?' <em>或</em> '+sizes.slice(1).join(' <em>或</em> '):'')+'</span><span class="d">'+basis+'</span></li>';
 });
 L.innerHTML=html;w.style.display=msg.length?'block':'none';w.textContent=msg.join(' ');
}
['ht','ins'].forEach(function(i){$(i).addEventListener('input',calc)});calc();
})();
</script>'''
body=body.replace("__DATA__",json.dumps(DATA,ensure_ascii=False,separators=(",",":")))
t=re.sub(r"<main id=\"main\">.*</main>",lambda m:'<main id="main">\n'+body+'\n</main>',t,flags=re.S)
t=re.sub(r"<title>.*?</title>",f"<title>{TITLE}｜彰化鐵德鐵馬</title>",t)
for k in ('name="description"','property="og:description"'):
    t=re.sub(rf'(<meta {k} content=")[^"]*',lambda m:m.group(1)+DESC,t)
t=re.sub(r'(<meta property="og:title" content=")[^"]*',lambda m:m.group(1)+TITLE+"｜彰化鐵德鐵馬",t)
t=t.replace("https://tedbike.com.tw/calculators/tire-pressure/",URL)
os.makedirs(R+"calculators/frame-size",exist_ok=True)
open(R+"calculators/frame-size/index.html","w",encoding="utf-8").write(t)
print("ok")
