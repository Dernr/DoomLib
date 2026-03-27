from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *

class ModItemWidget(QFrame):
    def __init__(self, filename, parent_inst):
        super().__init__()
        self.setObjectName("ModItem")
        self.filename = filename; self.parent_inst = parent_inst; self.setFixedHeight(30)
        lay = QHBoxLayout(self); lay.setContentsMargins(10, 0, 5, 0); lay.setSpacing(2)
        self.lbl = QLabel(filename); self.lbl.setObjectName("ModLabel"); self.lbl.setMinimumWidth(50)
        self.btn_up = QPushButton("▲"); self.btn_dn = QPushButton("▼"); self.btn_del = QPushButton("✕")
        for b in [self.btn_up, self.btn_dn, self.btn_del]:
            b.setObjectName("ModBtn"); b.setFixedSize(22, 22)
        self.btn_del.setStyleSheet("QPushButton:hover { color: #ff3333; }")
        self.btn_up.clicked.connect(lambda: self.parent_inst.move_mod(self.filename, -1))
        self.btn_dn.clicked.connect(lambda: self.parent_inst.move_mod(self.filename, 1))
        self.btn_del.clicked.connect(self.delete_self)
        lay.addWidget(self.lbl, stretch=1); lay.addWidget(self.btn_up); lay.addWidget(self.btn_dn); lay.addWidget(self.btn_del)

    def paintEvent(self, event):
        m = QFontMetrics(self.lbl.font())
        self.lbl.setText(m.elidedText(self.filename, Qt.ElideRight, self.lbl.width()))
        super().paintEvent(event)

    def delete_self(self):
        if self.parent_inst.main.ask_delete_mod(self.filename):
            if self.parent_inst.main.brain.delete_mod(self.parent_inst.name, self.filename):
                self.parent_inst.refresh_mods()

class InstanceWidget(QWidget):
    def __init__(self, name, main_window):
        super().__init__()
        self.name = name; self.main = main_window; self.is_expanded = False
        self.lay = QVBoxLayout(self); self.lay.setContentsMargins(0, 0, 0, 0); self.lay.setSpacing(0)
        self.head = QPushButton(f"▶  {self.name}"); self.head.setObjectName("InstHead"); self.head.setCheckable(True)
        self.head.clicked.connect(self.toggle)
        self.mod_container = QWidget(); self.mod_lay = QVBoxLayout(self.mod_container)
        self.mod_lay.setContentsMargins(0, 0, 0, 2); self.mod_lay.setSpacing(1); self.mod_container.setVisible(False)
        self.lay.addWidget(self.head); self.lay.addWidget(self.mod_container)

    def toggle(self):
        if not self.is_expanded:
            self.main.close_all_except(self); self.refresh_mods()
        self.is_expanded = not self.is_expanded
        self.mod_container.setVisible(self.is_expanded)
        self.head.setChecked(self.is_expanded)
        self.head.setText(f"{'▼' if self.is_expanded else '▶'}  {self.name}")
        # ГАРАНТИРОВАННОЕ ОБНОВЛЕНИЕ КНОПКИ
        self.main.update_btn()

    def refresh_mods(self):
        while self.mod_lay.count():
            it = self.mod_lay.takeAt(0).widget()
            if it: it.deleteLater()
        mods = self.main.brain.get_mods_in_instance(self.name)
        for m in mods: self.mod_lay.addWidget(ModItemWidget(m, self))

    def move_mod(self, fname, direction):
        if self.main.brain.reorder_mod(self.name, fname, direction): self.refresh_mods()

class SmoothScrollArea(QScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent); self.setWidgetResizable(True); self.setFrameShape(QFrame.NoFrame)
        self._target_value = 0; self._animation = QVariantAnimation(self); self._animation.setEasingCurve(QEasingCurve.OutExpo)
        self._animation.setDuration(600); self._animation.valueChanged.connect(lambda v: self.verticalScrollBar().setValue(v))

    def wheelEvent(self, event):
        delta = event.angleDelta().y(); curr = self.verticalScrollBar().value()
        start = self._target_value if self._animation.state() == QAbstractAnimation.Running else curr
        self._target_value = max(0, min(start - delta, self.verticalScrollBar().maximum()))
        self._animation.stop(); self._animation.setStartValue(curr); self._animation.setEndValue(self._target_value); self._animation.start()