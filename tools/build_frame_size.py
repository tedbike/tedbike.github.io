# 產生 calculators/frame-size/index.html（尺寸推估器）。
# 車款尺寸資料與計算邏輯在 assets/calc.js（TB.FRAME），只能用品牌官方資料；頁面內容在 tools/frame_size_body.html。
# 以胎壓頁為範本沿用 Header／Footer，並換成本頁的 Title、Description、Canonical 與結構化資料。執行：python3 tools/build_frame_size.py
import re,json,os
R=__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))+"/"
t=open(R+"calculators/tire-pressure/index.html",encoding="utf-8").read()
TITLE="公路車尺寸推估器｜依身高、跨高推估 Colnago、Wilier、Pinarello、Cannondale 車架尺寸"
DESC="輸入身高與跨下長度，依各品牌官方尺寸表與官方幾何（stack／reach）推估 Colnago、Wilier、Pinarello、Cannondale 車款的初步尺寸範圍，並估算參考座墊高度。精準尺寸請預約 Fitting。"
URL="https://tedbike.com.tw/calculators/frame-size/"
body=open(R+'tools/frame_size_body.html',encoding='utf-8').read()
t=re.sub(r"<main id=\"main\">.*</main>",lambda m:'<main id="main">\n'+body+'\n</main>',t,flags=re.S)
t=re.sub(r"<title>.*?</title>",f"<title>{TITLE}｜彰化鐵德鐵馬</title>",t)
for k in ('name="description"','property="og:description"'):
    t=re.sub(rf'(<meta {k} content=")[^"]*',lambda m:m.group(1)+DESC,t)
t=re.sub(r'(<meta property="og:title" content=")[^"]*',lambda m:m.group(1)+TITLE+"｜彰化鐵德鐵馬",t)
t=t.replace("https://tedbike.com.tw/calculators/tire-pressure/",URL)
t=re.sub(r'<script type="application/ld\+json">.*?</script>\n','',t,flags=re.S)
LD=[{"@context":"https://schema.org","@type":"WebApplication","name":"公路車尺寸推估器","url":URL,"applicationCategory":"UtilitiesApplication","operatingSystem":"Any","inLanguage":"zh-Hant-TW","isAccessibleForFree":True,"offers":{"@type":"Offer","price":"0","priceCurrency":"TWD"},"description":DESC,"softwareVersion":"2026.12","dateModified":"2026-12-11","provider":{"@id":"https://tedbike.com.tw/#store"}},
    {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"首頁","item":"https://tedbike.com.tw/"},{"@type":"ListItem","position":2,"name":"服務","item":"https://tedbike.com.tw/services/"},{"@type":"ListItem","position":3,"name":"公路車尺寸推估器","item":URL}]}]
t=t.replace("</head>","".join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False,separators=(",",":"))+'</script>\n' for x in LD)+"</head>",1)
os.makedirs(R+"calculators/frame-size",exist_ok=True)
open(R+"calculators/frame-size/index.html","w",encoding="utf-8").write(t)
print("ok")
