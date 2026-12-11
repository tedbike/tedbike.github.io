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

## 設計規範

- 色彩、字級、斷點、元件、圖片比例見 `docs/DESIGN-SYSTEM.md`；資料欄位與功能評估見 `docs/PRODUCT-DATA.md`。

## 其他規則

- 改 `assets/style.css` 後，所有 HTML 的 `style.css?v=N` 要一起加 1（快取更新）。
- 首頁 Hero 桌機版（≥1000px）以 style.css 的 `hero v3` 區塊為準：容器最大寬 1480px（`--px` 桌機版覆寫，Header 與各區塊同步對齊）、文字 35／圖片 65 Grid、桌機專用圖 `img/hero-wilier-desk.webp`（已裁切並提亮的車身圖，object-fit: contain，最寬 860px，不得裁切車輪）。Hero 高度沿用 v2 的 clamp，不要同時改高度與圖片尺寸。手機版規則不要動。
- 改首頁 Hero 或全站 CSS 後執行 `python3 tests/visual/hero_check.py`（Playwright 截 1366／1440／1920／2560／3440／390px，檢查車身完整、置中、尺寸，手機版須與基準逐像素相同）。確認新畫面後才用 `--update` 更新 `tests/visual/baseline/`。
- 首頁手機版（<1000px）區塊順序由 style.css 末段的 `main.home` flex order 控制：Hero → 最新消息 → Fitting（`hm-fit`）→ 品牌經銷（`hm-b`，六個品牌，桌機 3 欄）→ 主打車款（`hm-f`）→ 來店看車（`hm-s`）。桌機版維持 HTML 原順序。最新消息區塊由 news.py 產生，不加 class（預設 order:1）。
- 工具頁放在 `calculators/`，選單位置：服務 → 工具 → 各工具（桌機 dd2、手機 mg2）（`tools/` 是維護腳本，不要放網頁）。胎壓計算器：15% 下沉公式、前後負重 48/52、整體 ×0.94（對齊 SRAM 計算器）、無勾上限 72.5 psi；頁面必須保留免責聲明。尺寸推估器（calculators/frame-size）：Colnago 用官方尺寸表、Cannondale 用官方建議身高；Wilier Filante、Pinarello Dogma F 以同身高官方建議尺寸的 stack／reach 對照官方幾何（stack 為主）；耐力幾何車款（Rapida、New Dogma X）不推估。頁面由 tools/build_frame_size.py 產生（以胎壓頁為範本，會沿用其選單與頁尾），新增車款要用官方資料。
- 不得虛構價格、庫存、評價、證照；未確認的資料不上線。
- 品牌一律寫「經銷商」，不寫代理商。
