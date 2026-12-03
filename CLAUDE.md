# TEDBIKE 鐵德鐵馬官網：維護規則

靜態網站，部署在 GitHub Pages（tedbike.com.tw）。HTML 是已產生好的檔案，沒有建置框架。

## 商品價格：唯一資料來源

- 商品價格只改 `data/products.json` 的 `price_text`，不要直接改 HTML。
- 改完執行 `python3 tools/sync.py`，會同步商品頁、所有商品卡片、meta description、Product JSON-LD、search.json，並只更新實際變動頁面的 sitemap lastmod。
- 提交前執行 `python3 tools/sync.py --check`，必須顯示「檢查通過」。
- 新增商品時：先建立商品頁，再把商品加進 products.json 與 search.json，最後跑 `--check`。

## 其他規則

- 改 `assets/style.css` 後，所有 HTML 的 `style.css?v=N` 要一起加 1（快取更新）。
- 首頁 Hero 桌機版是 42/58 Grid（見 style.css 的 `hero v2` 區塊），手機版規則不要動。
- 不得虛構價格、庫存、評價、證照；未確認的資料不上線。
- 品牌一律寫「經銷商」，不寫代理商。
