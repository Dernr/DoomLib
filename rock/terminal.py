import subprocess
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QTextEdit, QLineEdit, QLabel, QFrame
from PySide6.QtCore import Qt, QTimer, QEvent
from PySide6.QtGui import QFont
from strings import STRINGS

# Более надежный ASCII шрифт
ASCII_DOOM = """
 ______   ______  ______  __    __  __      __  ______  
|  __  \ |  __  ||  __  ||  \  /  ||  |    |  ||  __  \ 
|  |  |  ||  |  ||  |  ||   \/   ||  |    |  ||  |__|  |
|  |  |  ||  |  ||  |  ||  |\/|  ||  |    |  ||   __  < 
|  |__|  ||  |__|||  |__|||  |  |  ||  |____|  ||  |__|  |
|______/ |______||______||__|  |__||______||__||______/ 
 --- TERMINAL SUBSYSTEM v0.7.7 ---
"""

class TerminalWindow(QDialog):
    def __init__(self, parent):
        super().__init__(parent); self.brain = parent.brain; S = STRINGS[self.brain.config["lang"]]
        self.setWindowTitle("DoomLib Terminal"); self.setFixedSize(720, 480); self.setStyleSheet("background-color: #000; border: 1px solid #1a1a1a;")
        lay = QVBoxLayout(self)
        self.output = QTextEdit(); self.output.setReadOnly(True); self.output.setFont(QFont("Consolas", 10))
        self.output.setStyleSheet("color: #00ff00; border: none; background: transparent;"); self.output.insertPlainText(ASCII_DOOM); lay.addWidget(self.output)
        
        ict = QHBoxLayout(); ict.setSpacing(0); pr = QLabel("> "); pr.setStyleSheet("color: #00ffcc; font: bold 16px Consolas;")
        self.input = QLineEdit(); self.input.setFont(QFont("Consolas", 11)); self.input.setPlaceholderText(S["term_placeholder"])
        self.input.setStyleSheet("background: transparent; color: #00ffcc; border: none; padding: 2px;"); self.input.returnPressed.connect(self.process_command)
        self.cur = QLabel("_"); self.cur.setStyleSheet("color: #00ffcc; font: bold 16px Consolas;")
        ict.addWidget(pr); ict.addWidget(self.input); ict.addWidget(self.cur)
        
        iwr = QFrame(); iwr.setStyleSheet("background: #050505; border-top: 1px solid #111;"); iwr.setLayout(ict); iwr.setFixedHeight(40); lay.addWidget(iwr)
        
        self.btm = QTimer(self); self.btm.timeout.connect(lambda: self.cur.setVisible(not self.cur.isVisible())); self.btm.start(500)
        self.input.setFocus(); self.curS = S; self.his = []; self.hidx = -1; self.input.installEventFilter(self)

    def eventFilter(self, obj, event):
        if obj == self.input and event.type() == QEvent.KeyPress:
            if event.key() == Qt.Key_Up and self.his:
                self.hidx = min(self.hidx + 1, len(self.his) - 1)
                self.input.setText(self.his[self.hidx]); return True
            elif event.key() == Qt.Key_Down:
                self.hidx = max(self.hidx - 1, -1)
                self.input.setText(self.his[self.hidx] if self.hidx != -1 else ""); return True
        return super().eventFilter(obj, event)

    def log_engine(self, text): self.output.append(f"<span style='color:#555;'>[ENGINE]: {text}</span>"); self.output.verticalScrollBar().setValue(self.output.verticalScrollBar().maximum())
    def log(self, text, color="#00ff00"): self.output.append(f"<span style='color:{color};'>{text}</span>")

    def process_command(self):
        cmd = self.input.text().strip()
        if not cmd: return
        self.his.insert(0, cmd); self.hidx = -1; self.log(f"\nroot@doomlib:~# {cmd}", "#ffffff"); self.input.clear()
        pts = cmd.split(); m = pts[0].lower(); args = pts[1:]
        if m.startswith("_"):
            try: self.log(subprocess.getoutput(cmd[1:]), "#888")
            except Exception as e: self.log(f"OS ERROR: {str(e)}", "#ff3333")
        elif m == "help": self.log(self.curS["term_help"], "#00ffcc")
        elif m in ["ls", "dir"]:
            for i in self.brain.get_instances(): self.log(f" -> {i}")
        elif m == "run" and args:
            if self.brain.launch(" ".join(args)): self.log("LAUNCHING...", "#00ffcc")
        elif m in ["cls", "clear"]: self.output.clear(); self.output.insertPlainText(ASCII_DOOM)
        elif m == "exit": self.close()
        else: self.log(f"COMMAND NOT FOUND: {m}", "#ff3333")
        self.output.verticalScrollBar().setValue(self.output.verticalScrollBar().maximum())