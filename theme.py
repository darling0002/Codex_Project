from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QCheckBox

PATHS = {
    "键盘连点": '<rect x="2" y="5" width="20" height="14" rx="3"/><path d="M6 9h.2 M10 9h.2 M14 9h.2 M18 9h.2 M6 12h.2 M10 12h.2 M14 12h.2 M18 12h.2 M9 15h6"/>',
    "鼠标连点": '<rect x="5" y="2" width="14" height="20" rx="7"/><path d="M12 6v4"/>',
    "录制回放": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3" fill="currentColor"/>',
    "热键设置": '<path d="M3 7h3m4 0h11M3 17h11m4 0h3"/><circle cx="8" cy="7" r="2.4"/><circle cx="16" cy="17" r="2.4"/>',
    "save": '<path d="M4 3h13l4 4v14H3V3zM8 3v6h8V3M7 21v-7h10v7"/>',
    "open": '<path d="M3 18V5h6l2 2h8v4M3 19l3-8h16l-3 8z"/>',
    "play": '<path d="M6 4l13 8-13 8z" fill="currentColor"/>',
    "stop": '<rect x="5" y="5" width="14" height="14" rx="2" fill="currentColor"/>',
    "tick": '<path d="M5 12l5 5 9-10" stroke-width="3"/>',
}


def icon(name, color="#515c71", logo=False):
    path = PATHS[name].replace("currentColor", color)
    if logo:
        path = ('<rect width="24" height="24" rx="6" stroke="none" fill="#574de3"/>'
                '<g transform="translate(3 3) scale(.75)">' + path + '</g>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">{path}</svg>'
    pix = QPixmap(128, 128)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    QSvgRenderer(svg.encode()).render(painter)
    painter.end()
    return QIcon(pix)


class Check(QCheckBox):
    def __init__(self, switch=False):
        super().__init__()
        self.switch = switch
        self.setFixedSize(40 if switch else 22, 22)
        self.setCursor(Qt.PointingHandCursor)
        self.tick = icon("tick", "white")

    def hitButton(self, point):
        return self.rect().contains(point)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        on = self.isChecked()
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#584ee5" if on else "#c8d0e0"))
        if self.switch:
            p.drawRoundedRect(0, 0, 40, 22, 11, 11)
            p.setBrush(Qt.white)
            p.drawEllipse(21 if on else 3, 3, 16, 16)
        else:
            p.drawRoundedRect(2, 2, 18, 18, 5, 5)
            if on:
                self.tick.paint(p, 3, 3, 16, 16)
            else:
                p.setBrush(Qt.white)
                p.drawRoundedRect(4, 4, 14, 14, 3, 3)
        if self.hasFocus():
            p.setPen(QColor("#8078ef"))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), 6, 6)
        p.end()


STYLE = """
QWidget { font: 14px "Microsoft YaHei UI"; color:#20293d; }
#window, QScrollArea, QScrollArea > QWidget > QWidget {background:#f5f6fb; border:0;}
#card, #footer {background:white; border:1px solid #e1e5ef; border-radius:15px;}
#footer {border-radius:0; border-width:1px 0 0 0;}
#title {font-size:22px;font-weight:700;}
#heading {font-size:17px;font-weight:600;}
#hint {color:#69758b; font-size:13px;}
#count {font-size:18px;font-weight:600;}
#status {background:#e8ebf3; color:#505d74; border-radius:13px; padding:4px 12px; font-size:13px;}
#status[active=true] {background:#ddf6eb; color:#087654;}
QPushButton {border:1px solid #dce1ec; background:white; border-radius:8px; padding:7px 14px;}
QPushButton:hover {background:#f3f2ff; border-color:#aaa4f7;}
QPushButton:pressed {background:#e7e4ff;}
QPushButton:disabled {color:#a1a8b6;}
QPushButton#nav {border:0; border-bottom:3px solid transparent; background:transparent; border-radius:0; color:#57637b; padding:10px 16px;}
QPushButton#nav:checked {border-color:#584ee5;color:#5046db;font-weight:600;}
QPushButton#nav:hover {background:#eeedfc;}
QPushButton#primary, QPushButton#danger {background:#574de3;color:white;border:0;font-weight:600;padding:10px 24px;}
QPushButton#primary:hover {background:#463ccc;}
QPushButton#danger {background:#d64156;}
QLineEdit, QComboBox, QSpinBox {background:#fff; border:1px solid #dce2ed; border-radius:6px; padding:3px 6px; min-height:21px; selection-background-color:#635bdf;}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {border-color:#635bdf;background:#fafaff;}
QLineEdit:disabled, QSpinBox:disabled {color:#8892a5; background:#f6f8fb; border-color:#edf0f6;}
QComboBox {padding:6px 12px; min-width:78px;}
QComboBox QAbstractItemView {background:white;selection-background-color:#584ee5;selection-color:white;}
QPlainTextEdit {border:1px solid #e5e8f0; border-radius:8px; background:#f8f9fe; padding:10px;}
#line {background:#ebedf4;}
QSpinBox::up-button, QSpinBox::down-button, QComboBox::drop-down {background:transparent; border:none; width:20px;}
QSpinBox::up-arrow {image:url("ASSET/up.svg"); width:10px; height:7px;}
QSpinBox::down-arrow, QComboBox::down-arrow {image:url("ASSET/chevron.svg"); width:10px; height:7px;}
QScrollBar:vertical {width:9px;background:transparent;}
QScrollBar::handle:vertical {background:#c4cce0; border-radius:4px; min-height:24px;}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {height:0;}
QToolTip {background:#242d41;color:white;padding:5px;}
""".replace("ASSET", Path(__file__).resolve().parent.as_posix())
