from PySide6.QtCore import QThread, Signal

class GameMonitor(QThread):
    finished = Signal(str); output_received = Signal(str)
    def __init__(self, process, name):
        super().__init__(); self.process = process; self.name = name
    def run(self):
        if self.process.stdout:
            for line in iter(self.process.stdout.readline, ""):
                if line: self.output_received.emit(line.strip())
        self.process.wait(); self.finished.emit(self.name)