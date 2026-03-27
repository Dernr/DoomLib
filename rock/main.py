import sys
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *

from logic import DoomBrain
from strings import STRINGS
from styles import QSS
from widgets import InstanceWidget, SmoothScrollArea
from dialogs import SettingsDialog, InfoDialog
from core import GameMonitor
from terminal import TerminalWindow

class DoomLib(QMainWindow):
    def __init__(self):
        super().__init__()
        self.brain = DoomBrain(); self.setWindowTitle("DoomLib v0.7.7")
        self.apply_res(self.brain.config.get("res", "1100x700")); self.setStyleSheet(QSS); self.setAcceptDrops(True)
        self.term_window = None; self.monitors = []
        cw = QWidget(); self.setCentralWidget(cw); lay = QHBoxLayout(cw); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)
        sd = QFrame(); sd.setObjectName("Sidebar"); sd.setFixedWidth(300); sl = QVBoxLayout(sd); sl.setContentsMargins(0, 10, 0, 0)
        self.l_lib = QLabel(); self.l_lib.setStyleSheet("margin-left: 20px; color: #333; font: bold 10px;")
        self.scroll = SmoothScrollArea(); self.scroll.setContextMenuPolicy(Qt.CustomContextMenu); self.scroll.customContextMenuRequested.connect(self.show_menu)
        self.lib_container = QWidget(); self.lib_lay = QVBoxLayout(self.lib_container)
        self.lib_lay.setContentsMargins(0,0,0,0); self.lib_lay.setSpacing(0); self.lib_lay.setAlignment(Qt.AlignTop); self.scroll.setWidget(self.lib_container)
        sl.addWidget(self.l_lib); sl.addWidget(self.scroll); lay.addWidget(sd)
        cn = QWidget(); cl = QVBoxLayout(cn); cl.setContentsMargins(40,40,40,20)
        self.logo_label = QLabel("<font color='#00ffcc'>DOOM</font><font color='#00ebbc'>LIB</font>")
        self.logo_label.setTextFormat(Qt.RichText); self.logo_label.setAlignment(Qt.AlignCenter); self.logo_label.setStyleSheet("font: bold 100px 'Impact'; margin-bottom: 20px;")
        self.art = QLabel(""); self.art.setAlignment(Qt.AlignCenter); self.art.setStyleSheet("background: transparent; border: 1px solid #111; min-height: 300px;")
        bt = QHBoxLayout(); self.b_st = QPushButton(); self.b_st.setObjectName("StartBtn"); self.b_st.setEnabled(False); self.b_st.clicked.connect(self.on_start)
        self.b_ex = QPushButton("↑"); self.b_ex.setObjectName("RoundBtn"); self.b_ex.setFixedSize(45, 45); self.b_ex.clicked.connect(self.on_export_click)
        self.b_te = QPushButton(">_"); self.b_te.setObjectName("RoundBtn"); self.b_te.setFixedSize(45, 45); self.b_te.clicked.connect(self.open_terminal)
        self.b_se = QPushButton("⚙"); self.b_se.setObjectName("RoundBtn"); self.b_se.setFixedSize(45, 45); self.b_se.clicked.connect(self.open_settings)
        self.b_in = QPushButton("i"); self.b_in.setObjectName("RoundBtn"); self.b_in.setFixedSize(45, 45); self.b_in.clicked.connect(lambda: InfoDialog(self).exec())
        bt.addWidget(self.b_st); bt.addStretch(); bt.addWidget(self.b_ex); bt.addWidget(self.b_te); bt.addWidget(self.b_se); bt.addWidget(self.b_in)
        cl.addWidget(self.logo_label); cl.addWidget(self.art, 5); self.l_au = QLabel(); self.l_au.setStyleSheet("color:#222; font-size:9px;"); cl.addWidget(self.l_au); cl.addLayout(bt); lay.addWidget(cn)
        self.apply_lang(); self.refresh()
        # ЗАПУСК УМНОЙ НАСТРОЙКИ
        QTimer.singleShot(500, self.run_auto_setup)

    def run_auto_setup(self):
        found = self.brain.auto_ingest()
        if found:
            S = STRINGS[self.brain.config["lang"]]
            msg_parts = []
            for type, name in found:
                if type == "wad": msg_parts.append(S["auto_setup_wad"].format(name))
                if type == "engine": msg_parts.append(S["auto_setup_engine"])
            QMessageBox.information(self, S["auto_setup_title"], "\n\n".join(msg_parts))

    def show_menu(self, pos):
        S = STRINGS[self.brain.config["lang"]]; m = QMenu(self)
        m.setStyleSheet("QMenu{background:#111;color:white;}QMenu::item:selected{background:#00ffcc;color:black;}")
        ac = m.addAction(S["menu_create"]); active_name = None; global_pos = self.scroll.viewport().mapToGlobal(pos); target = QApplication.widgetAt(global_pos)
        while target:
            if isinstance(target, InstanceWidget): active_name = target.name; break
            target = target.parentWidget()
        if active_name: m.addSeparator(); ad = m.addAction(S["menu_delete"])
        res = m.exec(QCursor.pos())
        if res == ac:
            n, ok = QInputDialog.getText(self, S["input_title"], S["input_label"])
            if ok and n and self.brain.create_inst(n): self.refresh()
        elif active_name and res == ad:
            if QMessageBox.question(self, "?", f"{S['menu_delete']} {active_name}?") == QMessageBox.Yes: self.brain.delete_inst(active_name); self.refresh()

    def dragEnterEvent(self, e): e.accept() if e.mimeData().hasUrls() else e.ignore()
    def dropEvent(self, e):
        w = self.get_active_inst()
        if w:
            for url in e.mimeData().urls(): self.brain.add_mod_to_instance(w.name, url.toLocalFile())
            w.refresh_mods()

    def on_export_click(self): QMessageBox.information(self, "Export", STRINGS[self.brain.config["lang"]]["msg_dev"])
    def open_terminal(self):
        if self.term_window is None: self.term_window = TerminalWindow(self)
        self.term_window.show(); self.term_window.activateWindow()

    def get_active_inst(self):
        for i in range(self.lib_lay.count()):
            w = self.lib_lay.itemAt(i).widget()
            if isinstance(w, InstanceWidget) and w.is_expanded: return w
        return None

    def update_art(self, name):
        p = self.brain.get_cover(name)
        if p: self.art.setPixmap(QPixmap(p).scaled(self.art.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)); self.logo_label.hide()
        else: self.art.setPixmap(QPixmap()); self.logo_label.show()

    def ask_delete_mod(self, fname):
        return QMessageBox.question(self, "!", f"{STRINGS[self.brain.config['lang']]['del_mod_ask']}\n{fname}", QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes

    def update_btn(self):
        w = self.get_active_inst(); S = STRINGS[self.brain.config["lang"]]
        if not w: self.b_st.setText(S["start"]); self.b_st.setEnabled(False); self.b_st.setProperty("active", "false"); self.b_st.setProperty("running", "false"); self.update_art("")
        else:
            self.b_st.setEnabled(True); self.update_art(w.name); run = self.brain.is_running(w.name)
            self.b_st.setText(S["stop"] if run else S["start"]); self.b_st.setProperty("active", "true"); self.b_st.setProperty("running", "true" if run else "false")
        self.b_st.style().unpolish(self.b_st); self.b_st.style().polish(self.b_st)

    def on_start(self):
        w = self.get_active_inst()
        if w:
            if self.brain.is_running(w.name): self.brain.kill(w.name); self.update_btn()
            else:
                p = self.brain.launch(w.name)
                if p:
                    self.update_btn(); m = GameMonitor(p, w.name); m.finished.connect(self.update_btn)
                    m.output_received.connect(lambda t: self.term_window.log_engine(t) if self.term_window else None)
                    m.start(); self.monitors.append(m)

    def close_all_except(self, target):
        for i in range(self.lib_lay.count()):
            w = self.lib_lay.itemAt(i).widget()
            if isinstance(w, InstanceWidget) and w != target:
                w.is_expanded = False; w.mod_container.setVisible(False); w.head.setChecked(False); w.head.setText(f"▶  {w.name}")

    def refresh(self):
        while self.lib_lay.count():
            item = self.lib_lay.takeAt(0).widget()
            if item: item.deleteLater()
        for n in self.brain.get_instances(): self.lib_lay.addWidget(InstanceWidget(n, self))

    def open_settings(self):
        if SettingsDialog(self).exec(): self.apply_lang(); self.apply_res(self.brain.config["res"]); self.update_btn()

    def apply_res(self, res):
        try:
            w, h = map(int, res.split('x')); self.resize(w, h)
            c = QScreen.availableGeometry(QApplication.primaryScreen()).center(); g = self.frameGeometry(); g.moveCenter(c); self.move(g.topLeft())
        except: pass

    def apply_lang(self):
        S = STRINGS[self.brain.config["lang"]]; self.l_lib.setText(S["library"]); self.l_au.setText(S["design_by"]); self.update_btn()

if __name__ == "__main__":
    app = QApplication(sys.argv); w = DoomLib(); w.show(); sys.exit(app.exec())