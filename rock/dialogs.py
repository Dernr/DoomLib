import webbrowser
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QComboBox, QHBoxLayout, QPushButton, QFrame
from PySide6.QtCore import Qt
from strings import STRINGS
from styles import QSS

class SettingsDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent); self.brain = parent.brain; S = STRINGS[self.brain.config["lang"]]
        self.setWindowTitle(S["settings_title"]); self.setFixedSize(400, 300); self.setStyleSheet(QSS)
        lay = QVBoxLayout(self); lay.addWidget(QLabel(S["lang_label"]))
        self.c_lg = QComboBox(); self.c_lg.addItems(["RU", "EN", "ZH", "JP", "ES", "FR", "PT"])
        self.c_lg.setCurrentText(self.brain.config["lang"]); lay.addWidget(self.c_lg)
        lay.addSpacing(10); lay.addWidget(QLabel(S["res_label"]))
        self.c_rs = QComboBox(); self.c_rs.addItems(self.brain.get_resolutions())
        self.c_rs.setCurrentText(self.brain.config.get("res", "1280x720")); lay.addWidget(self.c_rs)
        lay.addStretch(); btns = QHBoxLayout()
        b_sv = QPushButton(S["btn_save"]); b_sv.setObjectName("SquareBtn"); b_sv.clicked.connect(self.save_and_close)
        b_cn = QPushButton(S["btn_cancel"]); b_cn.setObjectName("SquareBtn"); b_cn.clicked.connect(self.reject)
        btns.addWidget(b_sv); btns.addWidget(b_cn); lay.addLayout(btns)

    def save_and_close(self):
        self.brain.save_config({"lang": self.c_lg.currentText(), "res": self.c_rs.currentText()}); self.accept()

class InfoDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent); self.brain = parent.brain; S = STRINGS[self.brain.config["lang"]]
        self.setWindowTitle(S["about_title"]); self.setFixedSize(520, 580); self.setStyleSheet(QSS)
        lay = QVBoxLayout(self); lay.setContentsMargins(25, 25, 25, 25); lay.setSpacing(15)
        
        # LOGO с разным тоном слов
        t = QLabel("<font color='#00ffcc'>DOOM</font><font color='#00f2c3'>LIB</font>")
        t.setTextFormat(Qt.RichText); t.setStyleSheet("font: bold 45px 'Impact';"); lay.addWidget(t, alignment=Qt.AlignCenter)
        
        desc = QLabel(S["slogan"]); desc.setStyleSheet("color: #555; font-size: 10px; font-weight: bold; letter-spacing: 2px;")
        lay.addWidget(desc, alignment=Qt.AlignCenter)
        auth = QLabel(S["design_by"]); auth.setStyleSheet("color: white; font-size: 13px; margin-top: 5px;")
        lay.addWidget(auth, alignment=Qt.AlignCenter)
        dns_card = QFrame(); dns_card.setStyleSheet("background: #0a0a0a; border: 1px solid #1a1a1a; border-radius: 10px;")
        dns_lay = QVBoxLayout(dns_card); dns_lay.addWidget(QLabel("РАЗБЛОКИРОВКА GEMINI (DNS):"), alignment=Qt.AlignCenter)
        dns_val = QLabel("PC: 176.99.11.77 | Android: dns.comss.one"); dns_val.setStyleSheet("color: #eee; font-family: 'Consolas'; font-size: 12px; border: none;")
        dns_lay.addWidget(dns_val, alignment=Qt.AlignCenter); lay.addWidget(dns_card)
        btn_g = QPushButton(S.get("btn_gemini_guide", "VIDEO GUIDE")); btn_g.setObjectName("SquareBtn"); btn_g.setFixedHeight(45)
        btn_g.clicked.connect(lambda: webbrowser.open("https://www.youtube.com/watch?v=D-vL0jW9bGo")); lay.addWidget(btn_g)
        lay.addStretch(); btn_don = QPushButton(S["btn_donate"]); btn_don.setObjectName("StartBtn")
        btn_don.setStyleSheet("font: 900 16px 'Segoe UI Black'; padding: 5px 20px;"); btn_don.setFixedHeight(60); btn_don.clicked.connect(lambda: webbrowser.open("https://www.donationalerts.com/r/derner_lib"))
        lay.addWidget(btn_don); ver = QLabel("BUILD v0.7.7 | 2026"); ver.setStyleSheet("color: #333; font-size: 9px;"); lay.addWidget(ver, alignment=Qt.AlignCenter)