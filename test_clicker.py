"""不向桌面发送实际输入。"""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from unittest import TestCase, mock

from PySide6.QtWidgets import QApplication
from pynput.keyboard import Key
from pynput.mouse import Button

import engine
from 键盘连点器 import App


class EngineTests(TestCase):
    def test_multiple_keys(self):
        cfg = engine.config({"keys": ["A，空格,Tab,左方向,f12", "q"], "key_enabled": [True, False]})
        self.assertEqual([job.key for job in engine.tasks(cfg)],
                         ["A", Key.space, Key.tab, Key.left, Key.f12])

    def test_order_burst_and_lock(self):
        jobs = engine.tasks(engine.config(dict(keys=["a", "b"], prios=[1, 3],
                              bursts=["1", "2"], delays=["0", "30"], burst_ivs=["0", "20"])))
        timeline = []
        stop = Event()
        device = mock.Mock()
        with mock.patch("engine.monotonic", return_value=0) as clock:
            def tap(key):
                timeline.append((key, round(clock.return_value * 1000)))
                if len(timeline) == 4:
                    stop.set()

            def advance(seconds):
                clock.return_value += seconds
                return stop.is_set()

            device.tap.side_effect = tap
            stop.wait = advance
            engine.keyboard_loop(stop, mock.Mock(), device, jobs, 0)
        self.assertEqual(timeline, [("b", 0), ("b", 20), ("a", 50), ("b", 100)])

    def test_mouse(self):
        device = mock.Mock()
        stop = Event()
        cfg = engine.config(dict(fix_pos=True, pos_x="-20", pos_y="18",
                                 ms_button="middle", ms_clicks="2"))
        engine.mouse_loop(stop, stop.set, device, cfg)
        self.assertEqual(device.position, (-20, 18))
        device.click.assert_called_once_with(Button.middle, 2)

    def test_playback(self):
        device = mock.Mock()
        events = engine.recording([[.2, "click", 1, 2, "right"], [.5, "move", 3, 4, None]])
        stop = mock.Mock()
        stop.wait.return_value = False
        with mock.patch("engine.monotonic", return_value=0):
            engine.playback(stop, mock.Mock(), device, events, 2, False)
        self.assertEqual(stop.wait.call_args_list, [mock.call(.1), mock.call(.25)])
        device.click.assert_called_once_with(Button.right, 1)
        self.assertEqual(device.position, (1, 2))
        with self.assertRaises(ValueError):
            engine.recording([[1, "unknown", 1, 2, None]])

    def test_sample_and_roundtrip(self):
        with mock.patch("engine.monotonic", side_effect=[0, .01, .07, .08]):
            recorder = engine.Recorder()
            recorder.move(1, 2)
            recorder.move(3, 4)
            recorder.click(1, 2, Button.left, True)
            recorder.click(1, 2, Button.left, False)
        self.assertEqual(len(recorder.events), 2)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "录制.json"
            engine.save(path, recorder.events)
            self.assertEqual(engine.recording(engine.read(path)), recorder.events)


class WindowTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication(["tests", "-platform", "offscreen"])

    def setUp(self):
        self.window = App(live=False)
        self.addCleanup(self.window.close)
        self.window.launch = mock.Mock()
        self.window.apply(engine.config({}))

    def test_hotkeys(self):
        w = self.window
        w.down(Key.f8, True)
        self.app.processEvents()
        self.assertIsNone(w.run_token)
        w.down(Key.f8)
        w.down(Key.f8)
        self.app.processEvents()
        old = w.run_token
        self.assertIsNotNone(old)
        w.up(Key.f8)
        w.down(Key.f8)
        w.up(Key.f8)
        self.app.processEvents()
        self.assertTrue(old.is_set())
        w.fields["trigger_mode"].setCurrentIndex(1)
        w.handle_key("f8", True)
        w.done(old, "")
        self.assertIsNotNone(w.run_token)
        w.handle_key("f8", False)
        self.assertIsNone(w.run_token)

    def test_persisted_format(self):
        cfg = engine.config(dict(keys=["空格"], ms_enabled=True, fix_pos=True, pos_x="-120"))
        self.window.apply(cfg)
        self.assertEqual(cfg, self.window.collect())
        for i in range(4):
            self.window.group.button(i).click()
            self.assertEqual(self.window.pages.currentIndex(), i)
