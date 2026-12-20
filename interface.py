from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout, QLineEdit, QPushButton,
    QComboBox, QSpinBox, QPlainTextEdit, QStackedWidget, QScrollArea, QButtonGroup,
)

from engine import COLUMNS, DEFAULTS
from theme import Check, STYLE, icon

BUTTONS = {"left": "左键", "right": "右键", "middle": "中键"}
HOTKEYS = {f"f{i}": f"F{i}" for i in range(1, 13)}


def label(text, style=""):
    item = QLabel(text)
    item.setObjectName(style)
    return item


def button(text, action, symbol=None):
    item = QPushButton(text)
    item.setCursor(Qt.PointingHandCursor)
    item.clicked.connect(action)
    if symbol:
        item.setIcon(icon(symbol))
    return item


def row(layout, *items):
    box = QHBoxLayout()
    box.setSpacing(12)
    for item in items:
        if item is None:
            box.addStretch()
        else:
            box.addWidget(label(item) if isinstance(item, str) else item)
    layout.addLayout(box)
    return box


def divider(layout):
    line = label("", "line")
    line.setFixedHeight(1)
    layout.addWidget(line)


def refresh(widget):
    widget.style().unpolish(widget)
    widget.style().polish(widget)
    widget.update()


def value(widget):
    if isinstance(widget, Check):
        return widget.isChecked()
    if isinstance(widget, QComboBox):
        return widget.currentData()
    if isinstance(widget, QSpinBox):
        return widget.value()
    return widget.text()


def assign(widget, data):
    if isinstance(widget, Check):
        widget.setChecked(bool(data))
    elif isinstance(widget, QComboBox):
        index = widget.findData(str(data).lower())
        widget.setCurrentIndex(max(0, index))
    elif isinstance(widget, QSpinBox):
        widget.setValue(int(data))
    else:
        widget.setText(str(data))


def field(default, options=None):
    if options:
        item = QComboBox()
        for key, text in options.items():
            item.addItem(text, key)
    elif isinstance(default, bool):
        item = Check(True)
    elif isinstance(default, int):
        item = QSpinBox()
        item.setRange(1, 10)
        item.setAlignment(Qt.AlignCenter)
    else:
        item = QLineEdit()
        item.setAlignment(Qt.AlignCenter)
        item.setMinimumWidth(52)
    assign(item, default)
    return item


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("键盘连点器")
        self.setObjectName("window")
        self.setStyleSheet(STYLE)
        logo = icon("键盘连点", "white", True)
        self.setWindowIcon(logo)
        self.setMinimumSize(720, 480)
        area = self.screen().availableGeometry()
        self.resize(min(900, area.width() - 32), min(772, area.height() - 52))
        options = dict(hotkey=HOTKEYS, replay_hotkey=HOTKEYS, ms_button=BUTTONS,
                       ms_clicks={"1": "单击", "2": "双击"},
                       trigger_mode={"toggle": "按一下切换", "hold": "按住连发"})
        self.fields = {k: field(v, options.get(k)) for k, v in DEFAULTS.items()}
        for k, widget in self.fields.items():
            if isinstance(widget, QLineEdit):
                widget.setFixedWidth(88)
            widget.setAccessibleName(k)
        self.columns = {k: [] for k in COLUMNS}
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        main = QVBoxLayout()
        main.setContentsMargins(26, 20, 26, 18)
        main.setSpacing(12)
        outer.addLayout(main, 1)
        mark = label("")
        mark.setPixmap(logo.pixmap(QSize(40, 40), self.devicePixelRatioF()))
        self.status = label("已停止", "status")
        self.count = label("0", "count")
        row(main, mark, label("键盘连点器", "title"), self.status, None,
            label("已发送", "hint"), self.count, label("次", "hint"))
        nav = QHBoxLayout()
        main.addLayout(nav)
        self.group = QButtonGroup(self)
        self.pages = QStackedWidget()
        main.addWidget(self.pages, 1)
        for title, build in zip(("键盘连点", "鼠标连点", "录制回放", "热键设置"),
                                (self.keyboard_page, self.mouse_page, self.record_page, self.settings_page)):
            tab = QPushButton(" " + title)
            tab.setObjectName("nav")
            tab.setCursor(Qt.PointingHandCursor)
            tab.setCheckable(True)
            glyph = icon(title)
            glyph.addPixmap(icon(title, "#5046db").pixmap(64), glyph.Mode.Normal, glyph.State.On)
            tab.setIcon(glyph)
            tab.setIconSize(QSize(19, 19))
            nav.addWidget(tab)
            self.group.addButton(tab, self.pages.count())
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            card = QWidget()
            card.setObjectName("card")
            layout = QVBoxLayout(card)
            layout.setContentsMargins(22, 18, 22, 18)
            layout.setSpacing(14)
            build(layout)
            scroll.setWidget(card)
            self.pages.addWidget(scroll)
        nav.addStretch()
        self.group.idClicked.connect(self.pages.setCurrentIndex)
        self.group.button(0).setChecked(True)
        foot = QWidget()
        foot.setObjectName("footer")
        bar = QVBoxLayout(foot)
        bar.setContentsMargins(26, 14, 26, 14)
        self.start_btn = button("", self.toggle)
        self.start_btn.setMinimumWidth(174)
        self.note = label("", "hint")
        row(bar, button(" 保存配置", self.save_config, "save"),
            button(" 读取配置", self.load_config, "open"), button("退出", self.close),
            None, self.note, self.start_btn)
        outer.addWidget(foot)
        self.fields["topmost"].toggled.connect(self.pin)
        self.fields["hotkey"].currentIndexChanged.connect(self.update_state)
        self.fields["replay_hotkey"].currentIndexChanged.connect(self.update_state)

    def pin(self, checked):
        visible = self.isVisible()
        self.setWindowFlag(Qt.WindowStaysOnTopHint, checked)
        if visible:
            self.show()

    def keyboard_page(self, layout):
        row(layout, label("按键序列", "heading"), self.fields["kb_enabled"], None,
            label("随机偏差  ±", "hint"), self.fields["kb_jitter"], label("毫秒", "hint"))
        divider(layout)
        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(7)
        layout.addLayout(grid)
        for c, title in enumerate(("序号", "启用", "按键", "间隔 (ms)", "延时 (ms)", "优先级", "连击次数", "连击间隔 (ms)")):
            grid.addWidget(label(title, "hint"), 0, c, Qt.AlignCenter)
            grid.setColumnStretch(c, [0, 0, 15, 11, 11, 9, 10, 13][c])
        for i in range(1, 11):
            grid.addWidget(label(f"{i:02}", "hint"), i, 0, Qt.AlignCenter)
            check = Check()
            for c, (key, default) in enumerate(COLUMNS.items(), 1):
                widget = check if c == 1 else field(default)
                self.columns[key].append(widget)
                widget.setAccessibleName(f"{key} {i}")
                if c == 1:
                    grid.addWidget(widget, i, c, Qt.AlignCenter)
                else:
                    check.toggled.connect(widget.setEnabled)
                    grid.addWidget(widget, i, c)
            check.setChecked(True)
        layout.addStretch()
        layout.addWidget(label("空白按键自动跳过，可用逗号分隔多个键。支持 F1–F12、空格、回车和方向键等。\n"
                               "同时到期时，优先级数字大的先执行。延时期间暂停其他按键。", "hint"))

    def mouse_page(self, layout):
        f = self.fields
        row(layout, label("鼠标连点", "heading"), f["ms_enabled"], None)
        divider(layout)
        row(layout, "鼠标按键", f["ms_button"], f["ms_clicks"], None)
        row(layout, "点击间隔", f["ms_interval"], "毫秒", None)
        row(layout, "随机偏差", "±", f["ms_jitter"], "毫秒", None)
        divider(layout)
        row(layout, "固定坐标", f["fix_pos"], None)
        row(layout, "X", f["pos_x"], "Y", f["pos_y"], None)
        for key in ("pos_x", "pos_y"):
            f[key].setEnabled(False)
            f["fix_pos"].toggled.connect(f[key].setEnabled)
        layout.addWidget(label("关闭时在光标当前位置点击。固定坐标使用桌面绝对像素，多屏可输入负值。", "hint"))
        layout.addStretch()

    def record_page(self, layout):
        f = self.fields
        self.rec_btn = button("", self.toggle_record)
        self.play_btn = button("", self.toggle_play)
        self.clear_btn = button("清空录制", self.clear_record)
        self.read_btn = button("读取录制", self.read_record, "open")
        self.write_btn = button("保存录制", self.write_record, "save")
        row(layout, label("鼠标录制", "heading"), None, self.rec_btn, self.play_btn, self.clear_btn)
        divider(layout)
        row(layout, "回放热键", f["replay_hotkey"], None, "速度倍率", f["replay_speed"],
            None, "重现轨迹", f["replay_moves"])
        self.summary = label("", "hint")
        layout.addWidget(self.summary)
        self.details = QPlainTextEdit()
        self.details.setReadOnly(True)
        self.details.setPlaceholderText("按 F7 开始录制，或读取已保存的录制文件。")
        layout.addWidget(self.details, 1)
        row(layout, self.write_btn, self.read_btn, None, label("键盘连点器录制.json", "hint"))

    def settings_page(self, layout):
        f = self.fields
        layout.addWidget(label("全局热键", "heading"))
        divider(layout)
        row(layout, "启停热键", f["hotkey"], None)
        row(layout, "触发方式", f["trigger_mode"], None)
        layout.addWidget(label("开关模式下再按一次停止。按住模式下松开热键停止。\n"
                               "F7 用于录制，回放热键在「录制回放」中设置。请避免热键冲突。", "hint"))
        divider(layout)
        row(layout, "窗口置顶", f["topmost"], None)
        layout.addStretch()
        layout.addWidget(label("退出时自动保存配置，下次启动自动读取。", "hint"))

    def collect(self):
        return {k: value(w) for k, w in self.fields.items()} | {
            k: [value(w) for w in widgets] for k, widgets in self.columns.items()}

    def apply(self, cfg):
        for k, widgets in self.columns.items():
            for widget, data in zip(widgets, cfg[k]):
                assign(widget, data)
        for k, widget in self.fields.items():
            assign(widget, cfg[k])

    def update_state(self):
        running = self.run_token is not None
        playing = self.play_token is not None
        recording = self.recorder is not None
        hot = self.fields["hotkey"].currentText()
        play = self.fields["replay_hotkey"].currentText()
        self.start_btn.setText(f"  {'停止' if running else '启动'}    {hot}")
        self.start_btn.setIcon(icon("stop" if running else "play", "white"))
        self.start_btn.setObjectName("danger" if running else "primary")
        refresh(self.start_btn)
        info = [self.running_label] if running else []
        if recording:
            info.append("录制中")
        if playing:
            info.append("回放中")
        self.status.setText(" · ".join(info) or "已停止")
        self.status.setProperty("active", bool(info))
        refresh(self.status)
        self.rec_btn.setText(("停止录制" if recording else "开始录制") + "  F7")
        self.play_btn.setText(("停止回放" if playing else "回放") + "  " + play)
        self.rec_btn.setEnabled(not playing)
        self.play_btn.setEnabled(not recording)
        for btn in (self.clear_btn, self.read_btn, self.write_btn):
            btn.setEnabled(not recording and not playing)
