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
- `python3 tests/visual/site_check.py`：主要頁面視覺回歸（手機 390、桌機 1440）；確認新畫面正確後才 `--update`。頂部公告文字與影片會遮蔽。（舊版首頁專用的 hero_check.py 已隨 2.0 改版移除。）

## 設計規範

- 色彩、字級、斷點、元件、圖片比例見 `docs/DESIGN-SYSTEM.md`；資料欄位與功能評估見 `docs/PRODUCT-DATA.md`。

## 其他規則

- 改 `assets/style.css` 後，所有 HTML 的 `style.css?v=N` 要一起加 1（快取更新）。
- 首頁（TEDBIKE 2.0，2026-12-12 上線）是獨立設計：樣式與 JS 都寫在 `index.html` 內，不載入 `assets/style.css`（只載入 `assets/app.js` 處理 GA4 事件）。改全站 CSS 不影響首頁，改首頁也不影響其他頁。首頁圖片放在 `img/v2/`。
- 首頁區塊順序（桌機與手機相同，2026-12-12 改版）：Fitting 首屏（`#fit-hero`，3D 捕捉影片＋「先 Fitting，後買車。」，全站唯一 H1）→ 本週精選 → 最新消息（news.py 產生）→ Fitting 設備・流程・價格（`#fitting`）→ 選購分類 → 新品上市 → 真實交車與改裝 → 品牌系列 → 來店看車。原本的 RIDE BETTER 雙車輪播已移除（店主決定），hero-filante／hero-y1rs-2027 圖片保留未刪；輪播 JS 在找不到 `#hv` 時會略過。
- 首頁所有價格都放在 `<a class="card" href="商品網址">…<div class="price">…</div></a>` 內，改 products.json 後跑 sync.py 會自動同步首頁價格。新增首頁商品時沿用這個結構；Filante 卡片的價格刻意寫「車架組 NT$238,000 起」（照片為皇家藍，屬 238,000 那組顏色）。
- 「本週精選」與「真實交車與改裝」是手動挑選的內容，換商品或案例時直接改 index.html；「店內現貨」標籤只放在商品頁已註明現貨的商品。
- 首頁本週精選的 RT Z 50（售價 NT$39,800）與 CAMP SR5 Pro（售價 NT$34,800）還沒有商品頁，也不在 products.json；價格寫死在首頁卡片（`<div class="card">`，非連結），照片為店主門市實拍（img/v2/p-rt-z50.webp、p-camp-sr5-pro.webp）。改價格要直接改 index.html；之後建立商品頁時改成 `<a class="card" href=…>` 並加進 products.json。
- 詢價清單（購物袋圖示）只在瀏覽器內記錄、可複製到 Facebook 私訊；線上購物車與結帳尚未開放，頁面已如實說明，不要寫成可以結帳。
- 工具頁放在 `calculators/`，選單位置：服務 → 工具 → 各工具（桌機 dd2、手機 mg2）（`tools/` 是維護腳本，不要放網頁）。規則見下方「專業計算器」。
- 不得虛構價格、庫存、評價、證照；未確認的資料不上線。
- 品牌一律寫「經銷商」，不寫代理商。
