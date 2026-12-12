# 閱讀萬花筒｜ReadMaud · 中文延伸閱讀

純靜態中文閱讀網站。首頁每天按香港日期，從內容已整理完成的篇章中抽選一篇；同一天固定顯示同一篇，也可按「換一篇」或搜尋篇章庫。

## 閱讀設定

- 字號可由 12px 調至 30px，行距可由 1.6 調至 2.2；配色有紙本、明亮及夜讀，亦可選預設字體、思源宋體或思源黑體。字號、行距、配色與字體會在同一瀏覽器保留，捲動及翻頁模式均適用。
- 一般捲動模式會在每段原文後直接展開總結與分析，仍可點擊標題收起。
- 「翻頁閱讀」可切換捲動／翻頁模式，並記住所選模式。直屏每次顯示一頁，橫屏顯示左右兩頁；右下角顯示當前頁碼。
- 可用上一頁／下一頁按鈕、左右方向鍵、Page Up／Page Down，或在手機原文區左右滑動翻頁。調整字號、行距、轉屏及切換專注模式會重新分頁，盡量保留原本的閱讀位置。
- 翻頁模式中，標亮字詞仍可點開注釋；「譯文與分析」會列出目前頁面所涉及的段落。白話文按鈕顯示「段落分析」。
- 翻頁使用短暫的水平滑動動畫，啟用系統的「減少動態效果」時取消動畫。
- 專注模式可與翻頁模式同時開啟，隱藏段落總結及分析；文言文仍保留譯文，白話文只顯示原文。
- 紙本主題使用 `#f8f4e6` 背景與 `#B54434` 主題色，注釋反白使用 `#fddea5`；所有主題以 NIPPON COLORS 實際使用的紙紋圖片原尺寸重複鋪排，並沿用其頂部光澤素材。
- 捲動及翻頁模式共用注釋浮窗，位置限制在目前可見畫面之內；較長的注釋在浮窗內捲動。閱讀頁不顯示文章出處連結。
- 「匯出 PDF」直接下載目前文章的 A4 PDF，只含篇名、作者、原文及頁碼，不含譯文、注釋、段落總結與分析。中文使用內嵌字體，可搜尋及複製；匯出程式與 PDF 字體在首次匯出時才載入。

字體與紙紋來源見 [`assets/NOTICE.md`](assets/NOTICE.md)，PDF 程式授權見 [`vendor/NOTICE.md`](vendor/NOTICE.md)。思源宋體與思源黑體的網頁字體均按現有文章字元製成子集；新增文章後須檢查字體覆蓋。PDF 匯出沿用思源宋體字體子集，缺少字元時會提示。

## 篇章主題

在篇章庫選擇一個主題，或在搜尋欄輸入主題的部分字詞。選單括號顯示全庫篇數，列表則同時套用文體、難度及搜尋條件。選擇「親情」後再搜尋「生死」，可找出同時涉及兩者的篇章。

新增篇章時，在 `data/articles/index.json` 的索引項目加入 `"themes": ["親情", "生死與哀悼"]` 等一至兩個主題，名稱取自同檔的 `themeGroups`。按全文立意選取，第二個主題須能獨立支持跨篇比較。只在背景出現的人物、景物或事件可略去。參閱[首版主題篇目表](docs/article-themes.md)。

## 文章資料結構

文章資料拆成「索引＋單篇檔案」，網站只在使用者開啟文章時載入該篇完整內容：

- `data/articles/index.json`：篇章列表、分類、簡介、檔案位置及是否已整理完成。首頁與篇章庫只載入此索引。
- `data/articles/<id>.json`：每篇文章獨立存放，包含原文、譯文、注釋、段落總結及分析。
- `article-template.json`：新增單篇文章時使用的內容範本。

### 新增文章

**恢復上架（2026-12-10）：** 《立字為據》（賴嘉騏，`article-152`，`order: 151`）已恢復下架前完整 134 段版本（原始提交 `2f6fb48a0fa02b63b1636cb7915ec2a77a9ffe60`），保留原有注釋、段旨及分析；每日抽選資格自香港日期 2026-12-11 起生效。

**保留編號（2026-12-02）：** 《獨善其身》及《鞋》已撤下，依序預留 `article-143`（`order: 142`）及 `article-150`（`order: 149`）。日後新收錄文章須先填補 143 號，再填補 150 號，各自使用相應 ID、檔名及 order，並插入原有索引位置（142 與 144 之間、149 與 151 之間）；若較早的預留號已填補，則使用下一個仍空缺的預留號。現有文章不重新編號或排序；填補後不再重用該編號。即使 Google Drive 原稿或合輯仍有《獨善其身》及《鞋》，也不要重新收錄這兩篇作品。

1. 複製 `article-template.json`，存成 `data/articles/<id>.json`。使用唯一且固定的 ID，例如 `article-52`；檔名須與 ID 相同。
2. 填寫文章內容。沿用既有欄位；`schemaVersion` 固定為 `1`。不需要在文章檔手動加入 `ready`。
3. 在 `data/articles/index.json` 的 `articles` 陣列加入一筆索引資料：`id`、`order`、`title`、`author`、`type`、`category`、`intro`、`sourceUrl`、`paragraphCount`、`ready`、`dailyFrom` 和 `data`。其中 `data` 使用 `./data/articles/<id>.json`；`paragraphCount` 填段落數。`ready: true` 的文章須有 `dailyFrom`（YYYY-MM-DD），表示開始參與每日抽選的香港日期。新增文章或把文章改為 ready 時，請把 `dailyFrom` 設為下一個香港日期，避免當日的抽選名單因文章變動而改變。
4. 只有完成必要內容的文章才設 `ready: true`。白話文須有每段原文、總結和分析；文言文還須有每段譯文和至少一項注釋。未完成可設為 `false`，仍會列在篇章庫，但不會被每日抽選。
5. 提交後，網站先讀索引；選取文章時才請求該篇 JSON。每篇資料會在目前頁面工作期間快取。

注釋的 `term` 必須出現在相應段落原文中，並按語境解釋詞義、詞性／活用、句式或古今異義；必要時補充上下文。教育局注釋優先。內容欄位與閱讀功能沿用原有格式，無須修改 `index.html`。

文章專屬分享頁使用 Cloudflare Pages Functions：`/share/<id>` 會直接回傳該篇文章的 Open Graph 與 Twitter 預覽資料，並在瀏覽器中開啟對應文章。部署時須保留 repo 根目錄的 `functions/` 和 `_routes.json`；Function 套用於 `/share/*`、`/sitemap.xml` 和 `/robots.txt`，一般頁面與靜態資產仍由 Pages 直接提供。網站地圖會列出首頁及 `ready: true` 的文章分享頁，`robots.txt` 會指向網站地圖。預覽圖片為全站共用的 1200 × 630 書頁插畫；標題、作者與簡介則按文章更新。封面檔案位於 `assets/share-card.jpg`。

## Cloudflare Pages 設定

在 Cloudflare Dashboard 前往 **Workers & Pages → Create application → Pages → Import an existing Git repository**，選擇 `cheukwing129/ReadMaud`，再設定：

| 設定 | 值 |
| --- | --- |
| Production branch | `main` |
| Framework preset | `None` |
| Root directory | 留空（repo 根目錄） |
| Build command | 留空 |
| Build output directory | `.` |

Cloudflare 官方指引：[Git integration](https://developers.cloudflare.com/pages/get-started/git-integration/) · [Static HTML](https://developers.cloudflare.com/pages/framework-guides/deploy-anything/)。
