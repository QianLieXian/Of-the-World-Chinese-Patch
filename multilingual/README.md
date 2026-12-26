# Of The World | Windows 語言補丁

遊戲為 Temmie Chang 的 [Of The World](https://tuyoki.itch.io/of-the-world)，原版英文可在作者頁面免費下載或自願付費。本套件只包含語言差分，不包含遊戲、模擬器或存檔。支援指定的 **V1.6.6** GBC ROM；不同版本不能混用。

| 選項 | 版本 | 說明 |
| --- | --- | --- |
| 1 | 简体中文 v1.0.0 | 原版簡中補丁，輸出內容完全相同 |
| 2 | 繁體中文（測試譯版） | 以既有簡中譯稿為底稿，校訂繁體語境、介面用語和點陣字。不是官方翻譯 |

此版未收錄其他語言；原版英文不重做。如果遇到不自然的說法、漏譯或字體問題，請到 [Issues](https://github.com/QianLieXian/Of-the-World-Chinese-Patch/issues) 附上場景、畫面和原版版本。不要上傳 ROM 或存檔。

## Windows 安裝

1. 完整解壓 Release 的 **Of-the-World-V1.6.6-Language-Patches.zip**，不要直接在 ZIP 裡執行。
2. 雙擊 **Patch-Multilingual.bat**，輸入語言編號，再選存有一份原版 .gbc 的**資料夾**。
3. 用 GBC 模擬器開啟新生成的 **of-the-world-zh-hant.gbc**（或 **of-the-world-zh-cn.gbc**）。原版不會被改動；若出現同名不同內容的 ROM，先移走或改名。建議另開存檔。

安裝可離線執行，無需 Python、另裝字型或以系統管理員身分執行。

## 實際畫面

![繁體標題、選項、序章](../docs/gameplay-zh-hant.png)

## 相容性與測試

- 兩種 V1.6.6 原版 SHA-256 與[簡中版本清單](../README.md#版本与兼容性)一致。
- 繁體輸出 SHA-256：7113c4da7f026e3554451d3878a02b2e2eff7179f193a3d5d09d4fb33e7a70ad。
- 第一遍：以原文抽取的 2,318 個唯一 ID 核對全表，逐項回讀 ROM 的 2,591 處一般對白與 64 處額外文字、36 組字庫和輸出校驗。重畫 186 張背景的文字及兩個標題按鈕。
- 第二遍：用 PowerShell 7.5.4 實測兩種原版、中文／空格路徑、數字選單、重複執行、錯誤版本、損壞差分及同名保護。用 PyBoy 實際驗證標題、確認選項及序章對白，未完整實玩所有場景，也未在 Windows 桌面復測 BAT 或選資料夾對話框。
- 肉眼抽查不能代替全劇情驗收。依現有補丁程式保留原作用語中的專有標誌與署名；未改戰鬥、聲音或事件觸發，不做新的語音字幕。

## 重製差分

保持原有簡中腳本和譯文不變。繁體文本在 **locale/zh-hant**；**dialogue.tsv** 用原始抽取順序的固定 ID，**ui.json** 對應選單和背景固定字串。變更後要保持原有的選項行數、順序和每個字格寬度，否則不能放進原 GBC 資料區。

在倉庫根目錄執行：

~~~sh
python -m pip install -r multilingual/requirements.txt
python multilingual/build.py ORIGINAL.gbc fusion-pixel-8px-monospaced-zh_hant.ttf zh-hant --out build/multilingual --check
~~~

使用 [Fusion Pixel Font 8px 定寬 v2026.11.10](https://github.com/TakWolf/fusion-pixel-font/releases/download/2026.11.10/fusion-pixel-font-8px-monospaced-ttf-v2026.11.10.zip) 的 zh_hant 檔。可重現的差分與回讀報告會寫到輸出目錄；原版及遊戲執行檔不會打進發行套件。字型來源許可隨附於 font/。

作品與藝術資產歸 Temmie Chang 及相關權利人。本補丁是非官方玩家作品。
