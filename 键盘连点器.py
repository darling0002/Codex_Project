"""Windows 桌面入口。监听器和工作线程通过 Qt 信号通知界面。"""
import sys
from collections import Counter
from threading import Event, Thread

from PySide6.QtCore import Signal, QTimer, Qt
from PySide6.QtWidgets import QApplication, QMessageBox
from pynput import keyboard, mouse

import engine as core
from interface import Window, BUTTONS, HOTKEYS, value


class App(Window):
    hotkey = Signal(str, bool)
    sent = Signal(object)
    finished = Signal(object, str)

    def __init__(self, live=True):
        self.run_token = self.play_token = self.recorder = None
        self.key_listener = self.mouse_listener = None
        self.events = []
        self.pressed = set()
        self.held = None
        self.total = 0
        self.live = live
        self.original = None
        self.extra = {}
        super().__init__()
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.note.clear)
        self.hotkey.connect(self.handle_key, Qt.QueuedConnection)
        self.sent.connect(self.increment, Qt.QueuedConnection)
        self.finished.connect(self.done, Qt.QueuedConnection)
        self.apply(core.config({}))
        if core.CONFIG.exists():
            self.load_config()
        self.update_state()
        self.show_record()
        if live:
            core.english_input()
            self.key_listener = keyboard.Listener(on_press=self.down, on_release=self.up)
            self.key_listener.start()

    def notify(self, message):
        self.note.setText(message)
        self.timer.start(3000)

    def error(self, message):
        QMessageBox.warning(self, "键盘连点器", str(message))

    def load_config(self):
        try:
            data = core.config(core.read(core.CONFIG))
            data["prios"] = [int(n) for n in data["prios"]]
            self.apply(data)
            self.original = self.collect()
            self.extra = {k: v for k, v in data.items() if k not in self.original}
            self.notify("已读取配置")
        except (OSError, TypeError, ValueError, OverflowError) as exc:
            self.error(exc)

    def save_config(self):
        cfg = self.collect()
        try:
            core.save(core.CONFIG, self.extra | cfg)
            self.original = cfg
            self.notify("已保存配置")
            return True
        except OSError as exc:
            self.error(exc)
            return False

    def down(self, key, injected=False):
        name = getattr(key, "name", None)
        if not injected and name in HOTKEYS and name not in self.pressed:
            self.pressed.add(name)
            self.hotkey.emit(name, True)

    def up(self, key, injected=False):
        name = getattr(key, "name", None)
        if not injected and name in self.pressed:
            self.pressed.remove(name)
            self.hotkey.emit(name, False)

    def handle_key(self, name, down):
        if not down:
            if name == self.held:
                self.stop()
        elif name == "f7":
            self.toggle_record()
        elif name == value(self.fields["hotkey"]):
            if value(self.fields["trigger_mode"]) == "hold":
                self.start()
                if self.run_token:
                    self.held = name
            else:
                self.toggle()
        elif name == value(self.fields["replay_hotkey"]):
            self.toggle_play()

    def launch(self, token, work, *args):
        def worker():
            try:
                work(token, lambda: self.sent.emit(token), *args)
            except Exception as exc:
                self.finished.emit(token, str(exc) or type(exc).__name__)
            else:
                self.finished.emit(token, "")
        Thread(target=worker, daemon=True).start()

    def increment(self, token):
        if token in (self.run_token, self.play_token):
            self.total += 1
            self.count.setText(f"{self.total:,}")

    def done(self, token, error):
        if token is self.play_token:
            self.stop_play()
            self.notify("回放失败" if error else "回放完成")
        elif token is self.run_token:
            self.stop()
        else:
            return
        if error:
            self.error(error)

    def toggle(self):
        if self.run_token:
            self.stop()
        else:
            self.start()

    def start(self):
        if self.run_token:
            return
        cfg = self.collect()
        try:
            jobs = core.tasks(cfg) if cfg["kb_enabled"] else []
            if not jobs and not cfg["ms_enabled"]:
                raise ValueError("请先启用键盘或鼠标连点")
            if cfg["ms_enabled"] and cfg["fix_pos"]:
                for k in ("pos_x", "pos_y"):
                    int(cfg[k] or 0)
        except ValueError as exc:
            self.error(exc)
            return
        if self.live:
            core.english_input()
        self.total = 0
        self.count.setText("0")
        self.run_token = Event()
        self.running_label = ("键盘 + 鼠标" if jobs and cfg["ms_enabled"] else
                              "键盘" if jobs else "鼠标") + "运行中"
        self.update_state()
        if jobs:
            self.launch(self.run_token, core.keyboard_loop, keyboard.Controller(), jobs,
                        core.number(cfg["kb_jitter"]) / 1000)
        if cfg["ms_enabled"]:
            self.launch(self.run_token, core.mouse_loop, mouse.Controller(), cfg)

    def stop(self):
        if self.run_token:
            self.run_token.set()
            self.run_token = None
            self.held = None
            self.update_state()

    def toggle_record(self):
        if self.play_token:
            return
        if self.recorder:
            self.mouse_listener.stop()
            self.events = self.recorder.events.copy()
            self.recorder = self.mouse_listener = None
            self.show_record()
        else:
            self.recorder = core.Recorder()
            self.mouse_listener = mouse.Listener(on_move=self.recorder.move,
                                                 on_click=self.recorder.click)
            self.mouse_listener.start()
            self.events = []
            self.details.clear()
            self.summary.setText("正在录制鼠标轨迹和点击，按 F7 停止")
        self.update_state()

    def show_record(self):
        clicks = Counter((x, y, b) for _, k, x, y, b in self.events if k == "click")
        total = sum(clicks.values())
        seconds = self.events[-1][0] if self.events else 0
        self.summary.setText(f"时长  {seconds:.2f} 秒      点击  {total} 次      "
                             f"移动采样  {len(self.events) - total} 点")
        totals = Counter(b for _, k, _, _, b in self.events if k == "click")
        lines = ["      ".join(f"{BUTTONS.get(b, b)}  {n} 次" for b, n in totals.items()), ""] if clicks else []
        lines.extend(f"({x}, {y})      {BUTTONS.get(b, b)}  ×  {n}"
                     for (x, y, b), n in clicks.items())
        self.details.setPlainText("\n".join(lines))

    def clear_record(self):
        self.events = []
        self.show_record()

    def read_record(self):
        try:
            self.events = core.recording(core.read(core.RECORD))
            self.show_record()
            self.notify("已读取录制")
        except (OSError, TypeError, ValueError, OverflowError) as exc:
            self.error(exc)

    def write_record(self):
        if not self.events:
            self.error("没有可保存的录制内容")
            return
        try:
            core.save(core.RECORD, self.events)
            self.notify("已保存录制")
        except OSError as exc:
            self.error(exc)

    def toggle_play(self):
        if self.play_token:
            self.stop_play()
        elif self.recorder:
            self.notify("请先停止录制")
        elif not self.events:
            self.notify("请先录制或读取录制")
        else:
            self.play_token = Event()
            self.update_state()
            speed = core.number(value(self.fields["replay_speed"]), .1, 1)
            self.launch(self.play_token, core.playback, mouse.Controller(), self.events.copy(),
                        speed, value(self.fields["replay_moves"]))

    def stop_play(self):
        if self.play_token:
            self.play_token.set()
            self.play_token = None
            self.update_state()

    def closeEvent(self, event):
        self.stop()
        self.stop_play()
        if self.recorder:
            self.toggle_record()
        if self.live and self.collect() != self.original:
            if self.original is not None or not core.CONFIG.exists():
                if not self.save_config():
                    event.ignore()
                    return
        if self.key_listener:
            self.key_listener.stop()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    if "--check" in sys.argv:
        window = App(live=False)
        if core.RECORD.exists():
            core.recording(core.read(core.RECORD))
        for index in range(window.pages.count()):
            window.group.button(index).click()
            window.grab()
        window.close()
        sys.exit(0)
    window = App()
    window.show()
    sys.exit(app.exec())
