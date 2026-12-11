# TEDBIKE 鐵德鐵馬官網：維護規則

靜態網站，部署在 GitHub Pages（tedbike.com.tw）。HTML 是已產生好的檔案，沒有建置框架。

## 商品價格：唯一資料來源

- 商品價格只改 `data/products.json` 的 `price_text`，不要直接改 HTML。
- 改完執行 `python3 tools/sync.py`，會同步商品頁、所有商品卡片、meta description、Product JSON-LD、search.json，並只更新實際變動頁面的 sitemap lastmod。
- 提交前執行 `python3 tools/sync.py --check`，必須顯示「檢查通過」。
- 新增商品時：先建立商品頁，再把商品加進 products.json 與 search.json，最後跑 `--check`。

## 最新消息：唯一資料來源

- 新增消息：先建立 `news/<id>/index.html`，再在 `data/news.json` 加一筆（實際發布日期、分類、標題、banner 短標題、摘要、主圖、fit），執行 `python3 tools/news.py`。
- 會自動同步：首頁頂部公告（最新 3 則）、首頁最新消息區塊（最新 3 則）、`/news/` 列表、NewsArticle JSON-LD、og:image、search.json（消息、文章、服務頁）、sitemap。
- 選單「文章」整合四類：最新消息、交車實錄、改裝升級（皆在 /news/ 分區，依 news.json 的 category 分組：交車實錄、改裝升級各自一區，其餘分類歸「最新消息」）與自行車專業知識（/articles/，列表由 news.py 複製到 /news/ 底部）。既有網址不要改。
- 不要手動改首頁公告或最新消息區塊。提交前執行 `python3 tools/news.py --check`。
- 新增專業文章後也執行一次 `tools/news.py`，文章會加入站內搜尋。

## 專業計算器（胎壓、尺寸推估）

- 公式與車款資料唯一來源：`assets/calc.js`（`TB.tire`、`TB.frame`、`TB.FRAME.models`）。網頁與測試共用，不要在頁面裡另寫一份公式。共用介面（分享、複製、GA4）在 `assets/calc-ui.js`。
- 版本：`TB.VERSION`（胎壓公式 v2.1、尺寸資料 2026.12，2026-12-11）。改公式或資料時：版本號、頁面「公式版本／資料版本／最後更新」、JSON-LD `softwareVersion`／`dateModified`、本檔一起更新；`tests/calc` 會檢查頁面版本與核心一致。
- 胎壓：7 組參考數據回歸（公路、乾地、標準胎體、700c、有鉤框）：後輪＝(36.33＋0.3624×系統重)×(實際胎寬÷30)^−0.9288（7 組實測，系統重 46～120 kg）、前輪＝後輪×0.94、無內胎×0.982（頁面有「有內胎／無內胎」切換，分享參數 `tl`）；改公式要用參考數據點重新回歸，不要憑感覺調係數；**網站與程式碼不得寫出其他品牌胎壓計算器的名稱或連結**（店主要求，避免法律風險）；胎寬校正 標示寬＋0.4×(內寬−19)、1 bar＝14.5038 psi。無勾上限＝5 bar（`5×14.5038` psi）；使用者可填外胎／輪框標示上限（bar 或 psi），結果與「畫面顯示的整數 psi、0.1 bar」都不得高於上限；有勾輪框未填上限且 >100 psi 時要提醒核對；下限顯示 25 psi。頁面必須保留免責聲明與計算方式。
- 尺寸：Colnago（V5Rs／C72、Y1Rs）用官方身高／跨下長度尺寸表、Cannondale SuperSix EVO Gen 5 用官方建議身高 →「原廠尺寸表」；Wilier Filante SLR ID2、Pinarello Dogma F 以同身高 Cannondale＋Colnago Y1Rs 建議尺寸的 stack／reach 平均對照官方幾何（stack 為主、reach 權重 0.5）→「網站推估」，兩者在頁面上用標籤分開。耐力幾何（Rapida、New Dogma X）、ACOL、X-LAB 不推估。新增車款只能用官方資料，並在 `url` 放原廠連結。尺寸頁由 `python3 tools/build_frame_size.py` 產生（內容在 `tools/frame_size_body.html`，以胎壓頁為範本沿用選單與頁尾，會換掉結構化資料）。
- 分享網址把輸入放在 `#` 後面；兩個計算器頁的 gtag config 固定 `page_location` 不含 `#`。GA4 只送事件名與 `calculator` 名稱，**不得送出身高、體重、跨下長度、胎壓等數值或個人資料**。
- GA4 事件：`calculator_start`、`calculator_complete`、`calculator_share`、`calculator_to_fitting`、`calculator_to_product`（連結上 `data-evt`，可用空白分隔多個事件）、`case_view`（案例頁 `<body data-case>`）、`product_inquiry`、`fitting_inquiry`。

## 品牌資料

- 六大品牌：Colnago、Wilier、Pinarello、Cannondale、ACOL、X-LAB。新增或移除品牌時，同步：Header（桌機＋手機）、Footer 品牌清單與 fine print、首頁品牌經銷、車款總覽、品牌頁（含 Brand JSON-LD）、首頁與聯絡頁 Store JSON-LD 的 brand、meta description、`llms.txt`、`tools/news.py` 的品牌搜尋條目、sitemap。`tests/seo_check.py` 會檢查選單、結構化資料與「四大／五大品牌」舊用語。

## 交車實錄與改裝升級

- 格式與規範見 `docs/CASE-TEMPLATE.md`。news.json 的 `case`（brand、related）由 news.py 產生文章底部統一連結區塊與 `data-case`。整車重量必須實秤並註明量測條件；不得虛構案例、評價、規格；客戶照片與故事須經同意。商品頁要回連案例。

## 測試（提交前）

- `node --test tests/calc/calc.test.mjs`：計算器單元測試（公式、上限、邊界值、官方表每一列、頁面版本）。
- `python3 tests/visual/calc_check.py`：計算器手機／桌機實際操作（輸入、錯誤提示、分享還原、溢出、GA4 不含數值）。
- `python3 tests/seo_check.py`：Title／Description／Canonical／H1、JSON-LD、sitemap、站內連結、品牌一致性。
- `python3 tests/visual/site_check.py`：主要頁面視覺回歸（手機 390、桌機 1440）；確認新畫面正確後才 `--update`。頂部公告文字與影片會遮蔽。
- 改首頁 Hero 或全站 CSS 另跑 `tests/visual/hero_check.py`（頂部公告文字已遮蔽）。

## 設計規範

- 色彩、字級、斷點、元件、圖片比例見 `docs/DESIGN-SYSTEM.md`；資料欄位與功能評估見 `docs/PRODUCT-DATA.md`。

## 其他規則

- 改 `assets/style.css` 後，所有 HTML 的 `style.css?v=N` 要一起加 1（快取更新）。
- 首頁 Hero 桌機版（≥1000px）以 style.css 的 `hero v3` 區塊為準：容器最大寬 1480px（`--px` 桌機版覆寫，Header 與各區塊同步對齊）、文字 35／圖片 65 Grid、桌機專用圖 `img/hero-wilier-desk.webp`（已裁切並提亮的車身圖，object-fit: contain，最寬 860px，不得裁切車輪）。Hero 高度沿用 v2 的 clamp，不要同時改高度與圖片尺寸。手機版規則不要動。
- 改首頁 Hero 或全站 CSS 後執行 `python3 tests/visual/hero_check.py`（Playwright 截 1366／1440／1920／2560／3440／390px，檢查車身完整、置中、尺寸，手機版須與基準逐像素相同）。確認新畫面後才用 `--update` 更新 `tests/visual/baseline/`。
- 首頁手機版（<1000px）區塊順序由 style.css 末段的 `main.home` flex order 控制：Hero → 最新消息 → Fitting（`hm-fit`）→ 專業工具（`hm-tool`：胎壓計算器、尺寸推估器、預約 Fitting）→ 品牌經銷（`hm-b`，六個品牌大字卡片，桌機 3 欄）→ 主打車款（`hm-f`）→ 來店看車（`hm-s`）。桌機版維持 HTML 原順序。最新消息區塊由 news.py 產生，不加 class（預設 order:1）。
- 工具頁放在 `calculators/`，選單位置：服務 → 工具 → 各工具（桌機 dd2、手機 mg2）（`tools/` 是維護腳本，不要放網頁）。規則見下方「專業計算器」。
- 不得虛構價格、庫存、評價、證照；未確認的資料不上線。
- 品牌一律寫「經銷商」，不寫代理商。
