# 键盘连点器 v1.0.0 使用说明

适用于 Windows x64。无需安装 Python。可以从 [GitHub Releases](https://github.com/darling0002/Codex_Project/releases/tag/key_auto-v1.0.0) 获取程序、模板和本说明。

## 选择下载方式

| 文件 | 怎么使用 |
| --- | --- |
| [完整 ZIP](https://github.com/darling0002/Codex_Project/releases/download/key_auto-v1.0.0/KeyAuto-v1.0.0-win-x64.zip) | 推荐首次使用。解压到可写文件夹，双击 `键盘连点器.exe`。两份示例 JSON 已按程序要求命名。 |
| [KeyAuto.exe](https://github.com/darling0002/Codex_Project/releases/download/key_auto-v1.0.0/KeyAuto.exe) | 与完整包中的程序相同，单独运行会使用内置默认值。可点击「保存配置」生成配置文件。 |
| [配置模板](https://github.com/darling0002/Codex_Project/releases/download/key_auto-v1.0.0/config.template.json) | 单独下载后改名为 `键盘连点器配置.json`，放在 EXE 旁。 |
| [录制模板](https://github.com/darling0002/Codex_Project/releases/download/key_auto-v1.0.0/recording.template.json) | 单独下载后改名为 `键盘连点器录制.json`，放在 EXE 旁。 |

**更新已有版本时**，先退出程序，备份两份个人 JSON，再替换 EXE。将完整包解压到新文件夹可避免模板覆盖原有设置。即使修改 EXE 的名称，程序仍使用上表中的中文 JSON 文件名。请在资源管理器中显示文件扩展名，以免重复添加 `.json`。

## 第一次使用

1. 启动程序，打开「键盘连点」。默认按键为 `1`，间隔 100 毫秒。试用时可以把间隔改为 500 毫秒。
2. 打开记事本并新建空白文档，将光标放在文档中。按 **F8** 开始连发，再按 **F8** 停止。
3. 只想使用鼠标连点时，关闭「按键序列」，启用「鼠标连点」，选择按键、单击或双击及间隔。默认点击光标当前位置，启用固定坐标后按桌面绝对像素定位。
4. 调整好参数后点击「保存配置」。下次启动会自动读取。运行期间修改连点参数，停止并重新启动连点后生效。

| 默认热键 | 功能 |
| --- | --- |
| **F8** | 启停键盘和鼠标连点。可在「热键设置」改为按住连发、松开停止。 |
| **F7** | 开始或结束鼠标录制。结束后点击「保存录制」才会写入文件。 |
| **F6** | 开始或中断回放。可在「录制回放」修改。 |

这些热键在切换到其他窗口后仍有效。F7 固定用于录制，其他热键请避免与它或彼此冲突。模拟按键会发送到当前活动窗口。程序启动和开始连点时会尝试切换到英文输入。

## 试用录制模板

打开「录制回放」，点击「读取录制」。模板包含 3 个示例移动点和 0 次点击。保持「重现轨迹」开启，按 F6，指针会在 1 秒内从 `(400, 300)` 经 `(450, 300)` 移到 `(500, 300)`。真实录制可能包含点击，请先核对窗口位置和屏幕布局。

## 编辑 JSON

建议先退出程序，用 UTF-8 保存 JSON。使用双引号，不要加入注释或末尾逗号。

- 配置中的 `keys`、`key_enabled`、`intervals`、`delays`、`prios`、`bursts`、`burst_ivs` 分别对应按键、启用状态、间隔、延时、优先级、连击次数和连击间隔。每组有 10 项，相同位置表示同一行。时间单位为毫秒。
- 录制文件是按时间排序的事件数组。每项依次为距开始的秒数、事件类型、X、Y 和鼠标按键。`move` 的按键为 `null`，`click` 常用 `"left"`、`"middle"` 或 `"right"`。空数组 `[]` 表示没有录制内容。
- 点击「清空录制」只清空内存。需要保存新录制时请先备份旧文件。

更多参数示例见[详细使用指南](https://github.com/darling0002/Codex_Project/blob/key_auto/docs/使用指南.md)。
