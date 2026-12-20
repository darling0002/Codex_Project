# Codex_Project

每个项目使用独立分支。默认分支 `master` 只保存这份项目索引。点击下表中的分支名查看源码，或直接打开项目说明。

| 分支 | 项目 | 平台与技术 | 功能与进度 |
| --- | --- | --- | --- |
| [`key_auto`](https://github.com/darling0002/Codex_Project/tree/key_auto) | [键盘连点器](https://github.com/darling0002/Codex_Project/blob/key_auto/README.md) | Windows · Python · PySide6 · pynput | 支持定时按键、鼠标连点、轨迹录制与回放、全局热键。已提供单元测试与单文件打包脚本。 |

## 下载键盘连点器

**Windows x64**　[下载完整 ZIP](https://github.com/darling0002/Codex_Project/releases/download/key_auto-v1.0.0/KeyAuto-v1.0.0-win-x64.zip) · [单独下载 EXE](https://github.com/darling0002/Codex_Project/releases/download/key_auto-v1.0.0/KeyAuto.exe) · [使用说明](https://github.com/darling0002/Codex_Project/blob/key_auto/docs/Usage.md)

首次使用建议下载完整包，解压后双击 `键盘连点器.exe`。包内提供默认配置、鼠标轨迹示例和离线说明。也可以在 [v1.0.0 发布页](https://github.com/darling0002/Codex_Project/releases/tag/key_auto-v1.0.0) 单独获取 JSON 模板和文件校验值。

## 获取源码

**下载源码**　先打开 [key_auto 分支](https://github.com/darling0002/Codex_Project/tree/key_auto)，再选择 **Code → Download ZIP**。在本页下载只会得到项目索引。

**使用 Git**　下面的命令直接检出键盘连点器项目。

```sh
git clone --branch key_auto --single-branch https://github.com/darling0002/Codex_Project.git key_auto
```

进入 `key_auto` 目录后，按 [项目说明](https://github.com/darling0002/Codex_Project/blob/key_auto/README.md) 安装依赖并运行。
