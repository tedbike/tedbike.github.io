# TEDBIKE 鐵德鐵馬官網：維護規則

靜態網站，部署在 GitHub Pages（tedbike.com.tw）。HTML 是已產生好的檔案，沒有建置框架。

## 商品價格：唯一資料來源

- 商品價格只改 `data/products.json` 的 `price_text`，不要直接改 HTML。
- 改完執行 `python3 tools/sync.py`，會同步商品頁、所有商品卡片、meta description、Product JSON-LD、search.json，並只更新實際變動頁面的 sitemap lastmod。
- 提交前執行 `python3 tools/sync.py --check`，必須顯示「檢查通過」。
- 新增商品時：先建立商品頁，再把商品加進 products.json 與 search.json，最後跑 `--check`。

## 最新消息：唯一資料來源

- 新增消息：先建立 `news/<id>/index.html`，再在 `data/news.json` 加一筆（實際發布日期、分類、標題、banner 短標題、摘要、主圖、fit），執行 `python3 tools/news.py`。
- 會自動同步：首頁影片上緣公告（`.hnw`，只放最新 1 則）、首頁最新消息區塊（最新消息、交車實錄、改裝升級、專業知識各取最新 1 篇）、`/news/` 列表、NewsArticle JSON-LD、og:image、search.json（消息、文章、服務頁）、sitemap。
- 選單「文章」整合四類：最新消息、交車實錄、改裝升級（皆在 /news/ 分區，依 news.json 的 category 分組：交車實錄、改裝升級各自一區，其餘分類歸「最新消息」）與自行車專業知識（/articles/，列表由 news.py 複製到 /news/ 底部）。既有網址不要改。
- 首頁影片上緣公告：分類「特價訊息」用紅色，其他用深藍，貼齊影片最上緣（不可往下移，會碰到車主的頭）。有期限的消息在 news.json 加 `until`（當天起自動收起，改顯示下一則）。
- 不要手動改首頁公告或最新消息區塊。提交前執行 `python3 tools/news.py --check`。
- 新增專業文章後也執行一次 `tools/news.py`，文章會加入站內搜尋。

## 共用元件：Header、Footer、延伸閱讀

- 全站（含首頁、404）共用同一份 Header／Footer：`tools/partials/header.html`、`footer.html`。改選單或頁尾只改這兩個檔，再執行 `python3 tools/layout.py`；選單目前位置（`aria-current`）自動產生。
- Header／Footer 樣式在 `assets/style.css` 檔尾的 `layout:start～layout:end`；`tools/layout.py` 會複製到首頁 `<style id="layout-css">`，不要手動改首頁那一段。
- 延伸閱讀（文章 ↔ 商品 ↔ Fitting ↔ 工具）來源是 `data/related.json`，連結文字自動取目標頁 H1。新增文章時一起補上對應商品頁。
- 三司達 SHIMANO 服務中心專題報導（`#media`）是長期區塊，固定在首頁（Fitting 之後、品牌系列之前）、關於我們、Fitting 頁（費用與預約之前），三處文字與連結相同；點擊送 GA4 `media_report_click`。
- 提交前執行 `python3 tools/layout.py --check`。

## 專業計算器（胎壓、尺寸推估）

- 公式與車款資料唯一來源：`assets/calc.js`（`TB.tire`、`TB.frame`、`TB.FRAME.models`）。網頁與測試共用，不要在頁面裡另寫一份公式。共用介面（分享、複製、GA4）在 `assets/calc-ui.js`。
- 版本：`TB.VERSION`（胎壓公式 v2.1、尺寸資料 2026.12，2026-12-11）。改公式或資料時：版本號、頁面「公式版本／資料版本／最後更新」、JSON-LD `softwareVersion`／`dateModified`、本檔一起更新；`tests/calc` 會檢查頁面版本與核心一致。
- 胎壓：7 組參考數據回歸（公路、乾地、標準胎體、700c、有鉤框）：後輪＝(36.33＋0.3624×系統重)×(實際胎寬÷30)^−0.9288（7 組實測，系統重 46～120 kg）、前輪＝後輪×0.94、無內胎×0.982（頁面有「有內胎／無內胎」切換，分享參數 `tl`）；改公式要用參考數據點重新回歸，不要憑感覺調係數；**網站與程式碼不得寫出其他品牌胎壓計算器的名稱或連結**（店主要求，避免法律風險）；胎寬校正 標示寬＋0.4×(內寬−19)、1 bar＝14.5038 psi。無勾上限＝5 bar（`5×14.5038` psi）；使用者可填外胎／輪框標示上限（bar 或 psi），結果與「畫面顯示的整數 psi、0.1 bar」都不得高於上限；有勾輪框未填上限且 >100 psi 時要提醒核對；下限顯示 25 psi；系統總重超出參考數據 46～120 kg（`TB.TIRE.SYS_RANGE`）時顯示適用範圍提醒（`sys_range`）；外胎標示寬÷輪框內寬不在 1.25～2.1（`FIT_RATIO`）時提醒確認原廠相容表（`width_fit`，不影響計算）。頁面必須保留免責聲明與計算方式。
- 尺寸：Colnago（V5Rs／C72、Y1Rs）用官方身高／跨下長度尺寸表、Cannondale SuperSix EVO Gen 5 用官方建議身高 →「原廠尺寸表」；Wilier Filante SLR ID2、Pinarello Dogma F 以同身高 Cannondale＋Colnago Y1Rs 建議尺寸的 stack／reach 平均對照官方幾何（stack 為主、reach 權重 0.5）→「網站推估」，兩者在頁面上用標籤分開。耐力幾何（Rapida、New Dogma X）、ACOL、X-LAB 不推估。新增車款只能用官方資料，並在 `url` 放原廠連結。尺寸頁由 `python3 tools/build_frame_size.py` 產生（內容在 `tools/frame_size_body.html`，以胎壓頁為範本沿用選單與頁尾，會換掉結構化資料）。
- 分享網址把輸入放在 `#` 後面；兩個計算器頁的 gtag config 固定 `page_location` 不含 `#`。GA4 只送事件名與 `calculator` 名稱，**不得送出身高、體重、跨下長度、胎壓等數值或個人資料**。
- GA4 事件：`calculator_entry_click`（首頁兩個工具入口）、`calculator_start`、`calculator_complete`、`calculator_share`、`calculator_to_fitting`、`calculator_to_product`（連結上 `data-evt`，可用空白分隔多個事件）、`case_view`（案例頁 `<body data-case>`）、`product_inquiry`（車款、品牌、人身部品、零件頁的電話與粉專按鈕都要有 `data-evt`，seo_check 會檢查）、`media_report_click`、`fitting_inquiry`（只計點電話／粉專）、`fitting_page_click`（前往 Fitting 頁）、`click_phone`、`click_facebook`（全站每次點擊都計，可與詢問事件同時送出）。改 `assets/app.js` 後 `app.js?v=N` 全站加 1。

## 品牌資料

- 八大品牌：Colnago、Wilier、Pinarello、Cannondale、ACOL、X-LAB、Thompson、KREX。新增或移除品牌時，同步：Header（桌機＋手機）、Footer 品牌清單與 fine print、首頁品牌經銷、車款總覽、品牌頁（含 Brand JSON-LD）、首頁與聯絡頁 Store JSON-LD 的 brand、meta description、`llms.txt`、`tools/news.py` 的品牌搜尋條目、sitemap。`tests/seo_check.py` 會檢查選單、結構化資料與「四大～七大品牌」舊用語。

## 交車實錄與改裝升級

- 格式與規範見 `docs/CASE-TEMPLATE.md`。news.json 的 `case`（brand、related）由 news.py 產生文章底部統一連結區塊與 `data-case`。整車重量必須實秤並註明量測條件；不得虛構案例、評價、規格；客戶照片與故事須經同意。商品頁要回連案例。

## 測試（提交前）

- `node --test tests/calc/calc.test.mjs`：計算器單元測試（公式、上限、邊界值、官方表每一列、頁面版本）。
- `python3 tests/visual/calc_check.py`：計算器手機／桌機實際操作（輸入、錯誤提示、分享還原、溢出、GA4 不含數值）。
- `python3 tests/seo_check.py`：Title／Description／Canonical／H1、JSON-LD、sitemap、站內連結、品牌一致性、搜尋／AI 搜尋爬蟲可讀取、全站營業時間文字與結構化資料一致。
- 推送到 GitHub 後，`.github/workflows/tests.yml` 會自動執行計算器單元測試、`--check` 與 seo_check。
- `python3 tests/visual/site_check.py`：主要頁面視覺回歸（手機 390、桌機 1440）；確認新畫面正確後才 `--update`。頂部公告文字與影片會遮蔽。（舊版首頁專用的 hero_check.py 已隨 2.0 改版移除。）

## 設計規範

- 色彩、字級、斷點、元件、圖片比例見 `docs/DESIGN-SYSTEM.md`；資料欄位與功能評估見 `docs/PRODUCT-DATA.md`。

## 其他規則

- 改 `assets/style.css` 後，所有 HTML 的 `style.css?v=N` 要一起加 1（快取更新）。
- 首頁（TEDBIKE 2.0，2026-12-12 上線）是獨立設計：樣式與 JS 都寫在 `index.html` 內，不載入 `assets/style.css`（只載入 `assets/app.js` 處理 GA4 事件）。除了共用 Header／Footer 區塊，改全站 CSS 不影響首頁，改首頁也不影響其他頁。首頁圖片放在 `img/v2/`。首頁所有 `<style>` 必須放在 `<head>`（放在 body 會造成版面跳動 CLS）；首屏影片 `preload="none"`，頁面載完才由 JS 播放，封面圖以 preload 優先載入；分類圖另有 `-480`、`-640` 小尺寸，換圖時一起重做。
- 首頁區塊順序（桌機與手機相同，2026-12-12 改版）：Fitting 首屏（`#fit-hero`，3D 捕捉影片＋「先 Fitting，後買車。」一行字、全站唯一 H1，店主要求不可斷成兩行）→ 選購分類（下方有胎壓計算器、車架尺寸推估器兩個入口 `.tl2`）→ 最新消息（news.py 產生）→ Fitting 設備・流程・價格（`#fitting`）→ 媒體專題（`#media`）→ 品牌系列 → 來店看車（不放照片）。店主已移除：RIDE BETTER 雙車輪播、本週精選、新品上市、真實交車與改裝。手機底部選單只有三項：車款、分類（`#cats`）、Fitting。
- 非八大品牌的整車放在車款總覽「其他車款」（`/bikes/#other`，選單：車款 → 其他車款），例如 CAMP SR5 Pro（`/bikes/camp-sr5-pro/`）。輪組品牌篩選含 RT（`/parts/#wheels-rt`，RT Z 50）。這兩項照片為店主門市實拍、規格未提供，頁面只寫已知資料。移除首頁區塊前，先確認裡面的商品都已有商品頁並列在分類頁。
- 詢價清單（購物袋圖示、抽屜、底部選單項目）已於 2026-12-12 依店主要求移除，因為尚無購物車功能；之後有線上購物車再加回，不要寫成可以結帳。
- 工具頁放在 `calculators/`，選單位置：服務 → 工具 → 各工具（桌機 dd2、手機 mg2）（`tools/` 是維護腳本，不要放網頁）。規則見下方「專業計算器」。
- 不得虛構價格、庫存、評價、證照；未確認的資料不上線。
- 品牌一律寫「經銷商」，不寫代理商。
- 變速套件（`/parts/#groupsets`）第一張是「整套圖」，由 `python3 tools/groupset_sets.py` 用官網單品照排成（單品照在 `tools/groupset_src/`，來源 `tools/groupset_sources.json`，由 localize 流程下載）。只放套件實際包含的零件；新增套件時一起加到 `SETS`。
- 變速套件在 `/parts/#groupsets` 依品牌分頁（SHIMANO、SRAM、Campagnolo，網址 `#groupsets-<品牌>`），一次只顯示一個品牌，不要改回全部列在一起。新增套件放進對應品牌的 `.gsb`；新增品牌時同步品牌按鈕與 `tools/partials/header.html`（桌機＋手機選單）。
