# -*- mode: python ; coding: utf-8 -*-
a = Analysis(['键盘连点器.py'], hiddenimports=['pynput.keyboard._win32', 'pynput.mouse._win32'],
             datas=[('chevron.svg', '.'), ('up.svg', '.')], excludes=['numpy', 'tkinter'])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name='键盘连点器_debug',
          console=True, upx=False)
