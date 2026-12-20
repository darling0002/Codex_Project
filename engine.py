"""连点与回放。所有工作线程只使用启动时的参数快照。"""
import ctypes
import json
import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import monotonic

from pynput.keyboard import Key
from pynput.mouse import Button

HOME = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
CONFIG = HOME / "键盘连点器配置.json"
RECORD = HOME / "键盘连点器录制.json"
COLUMNS = dict(key_enabled=True, keys="", intervals="100", delays="0",
               prios=1, bursts="1", burst_ivs="50")
DEFAULTS = dict(kb_enabled=True, kb_jitter="0", ms_enabled=False, ms_button="left",
                ms_clicks="1", ms_interval="100", ms_jitter="0", fix_pos=False,
                pos_x="0", pos_y="0", hotkey="f8", trigger_mode="toggle",
                topmost=False, replay_moves=True, replay_speed="1", replay_hotkey="f6")
SPECIAL = {"空格": "space", "回车": "enter", "上方向": "up", "下方向": "down",
           "左方向": "left", "右方向": "right"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, data):
    with NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as f:
        tmp = Path(f.name)
    try:
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2 if isinstance(data, dict)
                                  else None, allow_nan=False), encoding="utf-8")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def config(data):
    if not isinstance(data, dict):
        raise ValueError("配置应为 JSON 对象")
    result = DEFAULTS | data
    for field, default in COLUMNS.items():
        values = data.get(field, ["1"] if field == "keys" else [])
        if not isinstance(values, list):
            raise ValueError(f"配置项 {field} 格式错误")
        result[field] = (values + [default] * 10)[:10]
    return result


def recording(data):
    if not isinstance(data, list):
        raise ValueError("录制应为事件列表")
    events = []
    for row in data:
        if not isinstance(row, list) or len(row) != 5:
            raise ValueError("录制事件格式错误")
        t, kind, x, y, button = row
        t = float(t)
        if (not math.isfinite(t) or t < 0 or (events and t < events[-1][0])
                or kind not in ("click", "move")
                or (kind == "click" and button not in Button.__members__)):
            raise ValueError("录制时间或事件类型错误")
        events.append((t, kind, int(x), int(y), button))
    return events


def english_input():
    try:
        user, imm = ctypes.windll.user32, ctypes.windll.imm32
        user.LoadKeyboardLayoutW("00000409", 1)
        user.GetForegroundWindow.restype = imm.ImmGetContext.restype = ctypes.c_void_p
        window = ctypes.c_void_p(user.GetForegroundWindow())
        ctx = ctypes.c_void_p(imm.ImmGetContext(window))
        if ctx:
            imm.ImmSetOpenStatus(ctx, 0)
            imm.ImmReleaseContext(window, ctx)
    except (AttributeError, OSError):
        pass


def number(raw, minimum=0, fallback=0):
    try:
        n = float(raw)
        if math.isfinite(n) and n >= minimum:
            return n
    except (ValueError, TypeError):
        pass
    return fallback


@dataclass(frozen=True)
class Task:
    key: Key | str
    period: float
    delay: float
    priority: int
    burst: int
    gap: float


def tasks(cfg):
    result = []
    for enabled, raw, interval, delay, priority, burst, gap in zip(
            *(cfg[field] for field in COLUMNS)):
        if not enabled:
            continue
        for part in raw.replace("，", ",").split(","):
            name = part.strip()
            if not name:
                continue
            key = name if len(name) == 1 else getattr(Key, SPECIAL.get(name, name.lower()), None)
            if not isinstance(key, (str, Key)):
                raise ValueError(f"无法识别按键「{name}」")
            result.append(Task(key, number(interval, 10, 100) / 1000, number(delay) / 1000,
                               int(priority), int(number(burst, 1, 1)), number(gap, 10, 50) / 1000))
    if not result:
        raise ValueError("请至少启用一个非空按键")
    return result


def pause(stop, seconds, jitter):
    return stop.wait(max(.001, seconds + random.uniform(-jitter, jitter)))


def keyboard_loop(stop, tick, keyboard, jobs, jitter):
    origin = monotonic()
    due = [origin] * len(jobs)
    locked = origin
    while not stop.is_set():
        i = min(range(len(jobs)), key=lambda n: (due[n], -jobs[n].priority))
        remaining = max(locked, due[i]) - monotonic()
        if remaining > 0:
            pause(stop, remaining, jitter)
            continue
        job = jobs[i]
        for index in range(job.burst):
            if stop.is_set():
                return
            keyboard.tap(job.key)
            tick()
            if index + 1 < job.burst and pause(stop, job.gap, jitter):
                return
        now = monotonic()
        # 以统一起点计算下一周期，跳过该键连击期间已错过的次数。
        cycles = int((now - origin) / job.period) + 1
        due[i] = origin + cycles * job.period
        locked = now + job.delay


def mouse_loop(stop, tick, mouse, cfg):
    button = Button[cfg["ms_button"]]
    count = int(cfg["ms_clicks"])
    position = tuple(int(cfg[k] or 0) for k in ("pos_x", "pos_y")) if cfg["fix_pos"] else None
    interval = number(cfg["ms_interval"], 10, 100) / 1000
    jitter = number(cfg["ms_jitter"]) / 1000
    while not stop.is_set():
        if position:
            mouse.position = position
        mouse.click(button, count)
        tick()
        pause(stop, interval, jitter)


def playback(stop, tick, mouse, events, speed, moves):
    origin = monotonic()
    for when, kind, x, y, btn in events:
        if stop.wait(max(0, origin + when / speed - monotonic())):
            return
        if moves or kind == "click":
            mouse.position = (x, y)
        if kind == "click":
            mouse.click(Button[btn], 1)
        tick()


class Recorder:
    def __init__(self):
        self.start = monotonic()
        self.last_move = 0
        self.events = []

    def move(self, x, y):
        t = monotonic() - self.start
        if t - self.last_move >= .05:
            self.events.append((round(t, 3), "move", x, y, None))
            self.last_move = t

    def click(self, x, y, button, pressed):
        if pressed:
            self.events.append((round(monotonic() - self.start, 3), "click", x, y, button.name))
