# Of The World | V1.6.6 Windows 語言補丁

[下載 Windows 合併補丁 / Download](https://github.com/QianLieXian/Of-the-World-Chinese-Patch/releases/tag/v0.2.0-i18n)

遊戲為 Temmie Chang 的 [Of The World](https://tuyoki.itch.io/of-the-world)。作者頁面免費提供原版英文，可自願付費。本套件只有差分與安裝工具，**不包含原版 ROM、存檔或模擬器**。

| 選項 | 語言 | 用途 |
| --- | --- | --- |
| 1 | 简体中文 (v1.0.0) | 離線語言差分補丁。 |
| 2 | 繁體中文（測試版） | 離線語言差分補丁。 |
| 3 | English (original; no patch) | 原版英文，直接使用原版 ROM，不寫檔。 |
| 4 | 日本語（試験翻訳） | 離線語言差分補丁。 |
| 5 | 한국어 (시험 번역) | 離線語言差分補丁。 |
| 6 | Français (traduction expérimentale) | 離線語言差分補丁。 |
| 7 | Español (traducción experimental) | 離線語言差分補丁。 |
| 8 | Русский (пробный перевод) | 離線語言差分補丁。 |
| 9 | Deutsch (Testübersetzung) | 離線語言差分補丁。 |
| 10 | Português do Brasil (tradução de teste) | 離線語言差分補丁。 |
| 11 | Türkçe (deneme çevirisi) | 離線語言差分補丁。 |

简体中文 v1.0.0 保持原有內容。新增玩家譯文均為**測試版**，不是官方翻譯；如果發現漏譯、病句、圖文錯位或字形問題，請到 [Issues](https://github.com/QianLieXian/Of-the-World-Chinese-Patch/issues) 附版本、場景和截圖，勿上傳 ROM 或存檔。

## Windows 安裝

1. 把發行 ZIP 完整解壓。不要在 ZIP 裡直接執行。
2. 雙擊 **Patch-Multilingual.bat**，輸入語言數字，再選原版檔案所在的資料夾。同一下載包只需使用這一個 BAT。
3. 用 GBC 模擬器開啟新生成的 **of-the-world-語言代碼.gbc**。選 English 則使用已有的原版，不製作另一份。補丁不會覆蓋原版；同名輸出如果內容不同也不會覆蓋。

這個流程不需要網路、管理員權限、Python 或另外安裝字型。建議不同版本使用獨立存檔。

## 相容性與測試

兩種 V1.6.6 原版的大小與 SHA-256 詳見[簡中版本清單](../README.md#版本与兼容性)。相同版本號但不在相容清單內的 ROM 會拒絕使用。

各語言第一輪測試包括 2,318 個唯一正文 ID、2,591 處正文、64 處額外文字、186 項背景逐像素回讀、兩個標題按鈕、字庫映射和校驗。過長字串僅在符合條件時移至原版的空白 ROM 區；保留所有原始顯示指令和選項順序，驗證了返回位址、範圍及重疊。法文等拉丁字型使用 8 像素高的可變寬，避免無空間分詞或裁掉劇情。

第二輪測試使用解壓後的 PowerShell 安裝腳本與 PyBoy 模擬器。確認每個補丁可使用已支援的原版，驗證標題、是／否選項與序章。法文另測選「否」返回標題、重新開始、夢境中尤琪與澤拉的對話及攻擊教學。未在 Windows 桌面測檔案選擇視窗，未逐路線實玩全部結局，不增加語音或字幕。

| 語言 | 字庫數 | 延長文本記錄 | 翻譯後 ROM SHA-256 |
| --- | --- | --- | --- |
| 日本語 | 18 | 14 | 5cf24bc56ef599780e87f9665ba677862064b09f113c5292bf76d5fb4f5f2979 |
| 한국어 | 24 | 14 | 3faac474ff72bdec69e84927c91a7e6e3d296c1046de3986d229d9913df09bfc |
| Français | 1 | 844 | ed93e3cc8d084f074ec5beaca2c50c7d0f018fb055786efb56294d3e3ae1f7f2 |
| Español | 1 | 666 | 3f9df41095378a0a47ad7e875dc75acc4ae1bbc72dd9bb464cd7531e7f47d62d |
| Русский | 1 | 647 | fef18b8b706fb574c38fc20a3ad7697be7b7cdecdcda5b0f2cfb5c5e0d65b0c0 |
| Deutsch | 1 | 1176 | f29ae00692173cf493e45cb2784a41ffffae2a1e504c24b42e079ba0437e059e |
| Português (Brasil) | 1 | 625 | 81423dc2a391fb200dc3c4b60abfbdbeaf96ebbca2261dbf60e4e20e1c5665a6 |
| Türkçe | 1 | 648 | c7072d0c3a393d6f813dabd97617e8a2355d68cdf65097b2f1454da5c0b7f6cc |

## 實際畫面

![繁體標題、選項、序章](../docs/gameplay-zh-hant.png)

![日本語，PyBoy 實機畫面](../docs/gameplay-ja.png)
![한국어，PyBoy 實機畫面](../docs/gameplay-ko.png)
![Français，PyBoy 實機畫面](../docs/gameplay-fr.png)
![Español，PyBoy 實機畫面](../docs/gameplay-es.png)
![Русский，PyBoy 實機畫面](../docs/gameplay-ru.png)
![Deutsch，PyBoy 實機畫面](../docs/gameplay-de.png)
![Português (Brasil)，PyBoy 實機畫面](../docs/gameplay-pt-br.png)
![Türkçe，PyBoy 實機畫面](../docs/gameplay-tr.png)

## 建置

對照原始語境的譯文在 **locale/<語言代碼>**，正文 TSV 要維持 0–2317 的固定 ID 和原有對白順序。UI JSON 的鍵固定並保留選項行、分隔符和署名。維護過長句子時，不可刪掉意思以換取硬塞入視窗；建置程式會拒絕超出版面或緩衝區的文字。

在倉庫根目錄執行：

~~~sh
python -m pip install -r multilingual/requirements.txt
python multilingual/build.py ORIGINAL.gbc locale-font.ttf LANGUAGE --out build/multilingual --check
python multilingual/package.py ORIGINAL.gbc Of-the-World-V1.6.6-Language-Patches.zip
~~~

字庫使用 [Fusion Pixel Font 8px v2026.11.10](https://github.com/TakWolf/fusion-pixel-font/releases/download/2026.11.10/fusion-pixel-font-8px-monospaced-ttf-v2026.11.10.zip) 各語言的對應版本（詳見 manifest.json 的雜湊）；俄文西里爾字庫另採 [512x8 Sans](https://github.com/alexfru/512_8/tree/fb7ac0e226b5a285aa10cdd60e32e81133859cab) 公共領域字型。授權在 font/。引擎指令格式參照 [GBVM 的 VM 巨集](https://github.com/chrismaltby/gbvm/blob/main/include/vm.i)。原作與美術歸 Temmie Chang 及相應權利人所有。
