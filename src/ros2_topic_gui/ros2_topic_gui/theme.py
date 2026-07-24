from PyQt5.QtGui import QPalette, QColor

DARK_STYLESHEET = '''
QMainWindow { background-color: #0f0f23; }
QGroupBox {
    border: 1px solid #334466; border-radius: 6px;
    margin-top: 10px; font-weight: bold; color: #aabbcc;
}
QGroupBox::title {
    subcontrol-origin: margin; left: 10px; padding: 0 5px;
}
QComboBox {
    background: #1a1a2e; color: #c0c0d0;
    border: 1px solid #334466; border-radius: 4px;
    padding: 3px 8px; min-width: 100px;
}
QComboBox::drop-down { border: none; }
QComboBox QAbstractItemView {
    background: #1a1a2e; color: #c0c0d0;
    selection-background-color: #334466;
}
QPushButton {
    background: #1a1a2e; color: #c0c0d0;
    border: 1px solid #334466; border-radius: 4px;
    padding: 5px 15px;
}
QPushButton:hover { background: #2a2a3e; }
QPushButton:pressed { background: #3a3a5e; }
QStatusBar { background: #0a0a1a; color: #667788; border-top: 1px solid #1a1a2e; }
'''


def setup_dark_palette(app):
    p = app.palette()
    p.setColor(QPalette.Window, QColor(15, 15, 35))
    p.setColor(QPalette.WindowText, QColor(192, 192, 208))
    p.setColor(QPalette.Base, QColor(26, 26, 46))
    p.setColor(QPalette.Text, QColor(192, 192, 208))
    p.setColor(QPalette.Button, QColor(26, 26, 46))
    p.setColor(QPalette.ButtonText, QColor(192, 192, 208))
    p.setColor(QPalette.Highlight, QColor(51, 68, 102))
    app.setPalette(p)
