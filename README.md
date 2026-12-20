# 键盘连点器

[项目索引](https://github.com/darling0002/Codex_Project/tree/master) · [使用指南](docs/使用指南.md) · [下载本分支源码](https://github.com/darling0002/Codex_Project/archive/refs/heads/key_auto.zip)

一款适用于 Windows 的键盘和鼠标自动化工具。可以分别设置多个按键的触发周期，用同一个热键控制键盘与鼠标，也可以录制一段鼠标操作，按指定速度回放。

**Windows x64 免安装版**　[下载完整 ZIP](https://github.com/darling0002/Codex_Project/releases/download/key_auto-v1.0.0/KeyAuto-v1.0.0-win-x64.zip) · [只下载 EXE](https://github.com/darling0002/Codex_Project/releases/download/key_auto-v1.0.0/KeyAuto.exe) · [下载与使用说明](docs/Usage.md)

完整包解压后双击 `键盘连点器.exe` 即可运行，无需安装 Python。单独下载的 `KeyAuto.exe` 也可直接运行。[配置模板](templates/config.template.json)和[录制模板](templates/recording.template.json)可按需下载。

![键盘连点器的默认界面，包含十行独立的按键设置](docs/keyboard.png)

## 从源码运行

建议使用 Windows 和 Python 3.12。下载并解压本分支源码后，在包含 `requirements.txt` 的目录打开 PowerShell，依次执行以下命令。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe 键盘连点器.py
```

首次试用时，打开记事本并新建空白文档。保持默认设置，切换到记事本，按 **F8** 开始连续输入数字 `1`，再按 **F8** 停止。建议先把间隔调到 500 毫秒，便于观察。

> 模拟按键会发送到当前活动窗口，鼠标回放会移动桌面光标并执行点击。请先确认目标窗口和点击位置。程序启动和开始连点时会尝试切换到英文输入。

## 功能

| 页面 | 可配置内容 |
| --- | --- |
| 键盘连点 | 10 行按键，各自设置间隔、延时、优先级、连击次数和连击间隔，支持随机偏差 |
| 鼠标连点 | 左键、中键或右键，单击或双击，跟随光标或点击固定坐标 |
| 录制回放 | 记录鼠标轨迹和点击，统计点击位置与次数，调整播放速度，可选择仅重现点击 |
| 热键设置 | 设置全局启停键，选择按一下切换或按住连发，支持窗口置顶 |

默认使用 **F8** 启停连点、**F7** 启停录制、**F6** 启停回放。参数含义、操作示例和配置文件位置见[使用指南](docs/使用指南.md)。

## 测试与打包

在项目根目录运行测试。测试使用模拟设备和离屏窗口，不会向桌面发送真实按键或点击。

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

执行以下命令生成 Windows 单文件程序，并检查程序能否加载界面和本地数据。

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --workpath build/qt 键盘连点器.spec
.\dist\键盘连点器.exe --check
```

打包完成后可双击 `dist/键盘连点器.exe` 启动。源码仓库不包含 EXE、个人配置或鼠标录制数据。

## 代码结构

| 文件 | 职责 |
| --- | --- |
| [键盘连点器.py](键盘连点器.py) | 应用入口、热键监听、线程管理和界面事件 |
| [engine.py](engine.py) | 按键调度、鼠标点击、录制回放和 JSON 读写 |
| [interface.py](interface.py) | PySide6 窗口、四个功能页和表单数据 |
| [theme.py](theme.py)、`*.svg` | 样式、图标和开关控件 |
| [test_clicker.py](test_clicker.py) | 调度、回放、配置和热键测试 |
| [键盘连点器.spec](键盘连点器.spec) | PyInstaller 主打包脚本 |
