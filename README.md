# Of The World 简体中文汉化补丁

**补丁 v1.0.0** · **Game Boy Color** · **Windows 离线一键汉化**

[原作下载 · temmie / itch.io](https://tuyoki.itch.io/of-the-world#download)　|　[下载 v1.0.0 补丁与源码](https://github.com/QianLieXian/Of-the-World-Chinese-Patch/archive/refs/tags/v1.0.0.zip)　|　[反馈错字或显示问题](https://github.com/QianLieXian/Of-the-World-Chinese-Patch/issues)

本补丁将 Temmie Chang 的《Of The World》GBC 版翻译为简体中文。请自行下载原作。仓库仅提供差分补丁、译文、构建代码和效果截图。

## 多语言翻译 · Language patches

[多语言下载 / Download V1.6.6](https://github.com/QianLieXian/Of-the-World-Chinese-Patch/releases/tag/v0.2.0-i18n) · [安装说明 / Installation](multilingual/README.md)

一个 Windows BAT 选择语言，所有补丁共用同一个下载包。简体中文原版补丁不变；新增译文均为测试版。请自备原版 ROM。

### 繁體中文

Game Boy Color 版的非官方繁體中文測試補丁，包含對白、選單及圖中文字。[實機截圖](docs/gameplay-zh-hant.png)

### English (original)

The original English Game Boy Color release is [available from Temmie on itch.io](https://tuyoki.itch.io/of-the-world). The English option does not patch your ROM.

### 日本語訳

Game Boy Color 版の非公式日本語パッチ（試験翻訳）。会話・メニュー・画像内の文字に対応。 [截图 / Screenshot](docs/gameplay-ja.png)

### 한국어 번역

게임보이 컬러판의 비공식 한국어 패치입니다. 대사, 메뉴, 이미지 글자를 번역한 시험판입니다. [截图 / Screenshot](docs/gameplay-ko.png)

### Traduction française

Patch français non officiel et expérimental pour la version Game Boy Color : dialogues, menus et textes des graphismes. [截图 / Screenshot](docs/gameplay-fr.png)

### Traducción al español

Parche experimental no oficial para Game Boy Color: diálogos, menús y textos de los gráficos. [截图 / Screenshot](docs/gameplay-es.png)

### Русский перевод

Неофициальный пробный русификатор для Game Boy Color: диалоги, меню и надписи на изображениях. [截图 / Screenshot](docs/gameplay-ru.png)

### Deutsche Übersetzung

Inoffizieller deutscher Testpatch für die Game-Boy-Color-Version mit Dialogen, Menüs und Grafiktexten. [截图 / Screenshot](docs/gameplay-de.png)

### Tradução em português do Brasil

Patch de tradução experimental e não oficial para Game Boy Color, com diálogos, menus e textos em imagens. [截图 / Screenshot](docs/gameplay-pt-br.png)

### Türkçe yama

Game Boy Color sürümü için resmî olmayan deneme çevirisi: diyaloglar, menüler ve görsellerdeki yazılar. [截图 / Screenshot](docs/gameplay-tr.png)

## 三步开始游戏

1. 在 [itch.io 原作页面](https://tuyoki.itch.io/of-the-world) 点 **Download Now**，选择 **of-the-world_V1.6.6.gbc**。作者可能更新文件，支持范围以文末的 SHA-256 为准。
2. 下载补丁 ZIP，**完整解压**。将原版文件拖到 **Patch.bat** 上，也可以把唯一一份原版 .gbc 放在 BAT 旁边后双击。
3. 等提示“汉化完成”，用支持 GBC 的模拟器打开原版旁边生成的 **of-the-world-zh.gbc**。

汉化过程不联网，无需管理员权限、Python 或额外字体。保留原文件，遇到同名且内容不同的输出会停止。建议新开存档，旧版存档请单独备份，参见[作者的版本说明](https://tuyoki.itch.io/of-the-world/devlog/1862208/v166-browser-gbc-file-updated)。

## 汉化截图

以下画面取自 PyBoy 模拟器，选自标题菜单、故事序章和第一场梦境。

![开始游戏、确认选项、森林序章以及尤琪与泽拉的对话](docs/gameplay.png)

![繁體中文版的標題、選項與序章，PyBoy 實際畫面](docs/gameplay-zh-hant.png)

## 翻译范围

- 2,318 条去重正文，连同重复对白、选项和片尾等共处理 2,655 处文本。
- 包括主线、村民支线、隐藏房间、物品说明、调试室和结局。保留角色语气、笑点停顿和前后呼应。
- 修改了 186 张背景的文字区域，另处理标题按钮。覆盖状态栏、配药材料表、博客、小游戏及存档界面。
- 使用 8 像素点阵字库，保留原版英文标题标志和制作人员署名。按键提示采用 GBC 的 A / B 键。

已验证开场和梦境对白、字库回读、背景图块及文件校验。尚未逐条实玩全部结局和分支。反馈时请附场景、对话前后文、截图和模拟器名称。

## 版本与兼容性

汉化版本 **v1.0.0**。2026 年 12 月 15 日核对的作者下载页标注游戏版 **V1.6.6**。本地 GBC 样本与同期网页样本相差 11 字节，涉及全局校验、构建标识及五处按键提示。两者均为 2,097,152 字节。脚本按内容识别，改名不会改变兼容性。

| 文件 | SHA-256 |
| --- | --- |
| GBC 原版样本 | `d8445f1d8bae56300a263c2feaa7778dae49fe43c5732f4f820fb24ecc93c716` |
| 网页端 ROM 样本 | `23bd14a66c7621ff409042fcee59556042c3cd5a7823dbcc886a2d4f1f31219d` |
| 中文版 v1.0.0 | `65f236d027693f489f928aa1cc15125c93802e38de5ea57c08b2092db4e4e7a7` |

**校验失败怎么办？** 先确认解压完整、原版没有打过其他补丁。若作者发布了新版本，请在 Issues 提供版本号与哈希，不要上传 ROM 或存档。模拟器键位请按自己的手柄映射设置。

## 从源码构建

普通玩家只需要 Patch.bat、patch.ps1 和 patch/zh.gz。维护译文时可用 Python 3.12 和 Pillow 从头生成补丁。

1. 准备上表第一种 GBC 原版样本。下载 [Fusion Pixel Font 2026.11.10](https://github.com/TakWolf/fusion-pixel-font/releases/download/2026.11.10/fusion-pixel-font-8px-monospaced-ttf-v2026.11.10.zip)，解压其中的 fusion-pixel-8px-monospaced-zh_hans.ttf。
2. 将两份文件放在仓库根目录，原版命名为 of-the-world.gbc。在该目录运行以下命令。

```powershell
python -m pip install -r requirements.txt
python build.py of-the-world.gbc fusion-pixel-8px-monospaced-zh_hans.ttf --check
```

脚本在临时目录中从原版解码背景和对白，构建字库、重新排版并回写图块。输出到 build/。加上 `--check` 会验证中文版哈希及随附的 XOR 差分。修改译文后去掉该参数，发布新版前同步更新差分文件及两处目标哈希。

| 文件 | 用途 |
| --- | --- |
| [src/zh.tsv](src/zh.tsv) | 每行一个数字 ID 和一条中文译文，用制表符分隔，含剧透 |
| [src/extract.py](src/extract.py) | 从原版提取对白，保留头像及控制码 |
| [src/scan.py](src/scan.py) | 从 GBC 图块还原背景 |
| [src/compile_rom.py](src/compile_rom.py) | 菜单译文、字库分组、换行、图块重绘及 ROM 校验 |
| [patch.ps1](patch.ps1) | 校验原版、应用差分、验证中文版后另存 |

## 致谢

原作与美术归 Temmie Chang 及相应权利人所有。请通过 [temmie 的 itch.io 主页](https://tuyoki.itch.io/) 支持作者。此为非官方玩家汉化项目。

像素字体来自 [缝合像素字体 Fusion Pixel Font](https://github.com/TakWolf/fusion-pixel-font)。字体及其来源许可见 [OFL](font/OFL.txt) 和 [LICENSES](font/LICENSES)。

![日本語，PyBoy 實際畫面](docs/gameplay-ja.png)

![한국어，PyBoy 實際畫面](docs/gameplay-ko.png)

![Français，PyBoy 實際畫面](docs/gameplay-fr.png)

![Español，PyBoy 實際畫面](docs/gameplay-es.png)

![Русский，PyBoy 實際畫面](docs/gameplay-ru.png)

![Deutsch，PyBoy 實際畫面](docs/gameplay-de.png)

![Português (Brasil)，PyBoy 實際畫面](docs/gameplay-pt-br.png)

![Türkçe，PyBoy 實際畫面](docs/gameplay-tr.png)
