# 商品與內容資料管理

版本：2026-12-23

## 目前架構（不需要另建資料庫）

| 資料 | 唯一來源 | 同步工具 | 會自動更新 |
|---|---|---|---|
| 商品價格 | `data/products.json`（171 項） | `python3 tools/sync.py` | 商品頁價格、所有商品卡片、meta、Product JSON-LD、search.json、sitemap lastmod |
| 最新消息 | `data/news.json` | `python3 tools/news.py` | 首頁頂部公告、首頁最新消息、/news/ 列表、NewsArticle JSON-LD、og:image、search.json、sitemap |
| Header、Footer、延伸閱讀 | `tools/partials/`、`data/related.json` | `python3 tools/layout.py` | 全站每一頁（含首頁、404） |
| 外連圖片 | — | `tools/localize_images.py`（GitHub Actions） | 下載回 `/img/`，產生 WebP 640／1200 |

網站是 GitHub Pages 靜態網站，用 JSON + Python 工具已能做到「改一處、全站同步」，且零主機費用。商品數量在數百項以內都不需要 CMS 或 Cloudflare D1；等到需要店家自己在後台上架時，再評估 CMS（例如 Decap CMS 搭配 GitHub）。

## products.json 欄位

已有：`id`、`url`（Canonical）、`name`、`brand`、`category`、`price_text`、`image`、`source`。

規格、描述、尺寸、配色、圖片與 SEO 文字目前寫在各商品頁 HTML 內（每項只有一份，不會分散）。

建議日後新增（選填，需店家提供真實資料後才填，不可推測）：

- `status`：`現貨`／`預訂`／`洽詢`。目前現貨狀態只寫在商品頁文字中。
- `type`：`車架組`／`整車`（車款類）。
- `published`、`updated`：發布日期與實際更新日期（`sync.py` 已自動更新 sitemap lastmod）。
- `related`：相關商品 id 清單。

## 瀏覽與選購功能評估

已有：品牌分類頁、零件分類錨點、輪組品牌篩選（`/parts/#wheels-vision` 等）、配色切換、多角度圖庫、電話與 Facebook 詢價入口、Fitting 預約入口、站內搜尋（含同義字、消息與文章）。

暫不建議開發：會員、購物車、線上金流、訂單管理、AI 客服、CRM。高階車款以詢價與預約看車為主，等店家明確需要再做。

可考慮的下一步（依商品數量成長）：

1. 人身部品與零件列表加上「品牌」快速篩選（同輪組做法，純前端、不新增網址）。
2. 車款頁加上車架幾何表（需取得官方 Geometry 資料）。
3. 商品頁大圖點擊放大（目前可左右滑動瀏覽）。

## SEO 原則

- 站內搜尋頁 `/search/` 為 `noindex,follow`；篩選以 `#hash` 實作，不產生新網址，不會造成索引膨脹。
- 尚無商品的分類不建立空白頁面。
