QSS = """
QMainWindow { background: #050505; }
QFrame#Sidebar { background: #070707; border-right: 1px solid #111; }

QScrollBar:vertical { border: none; background: #050505; width: 4px; }
QScrollBar::handle:vertical { background: #1a1a1a; border-radius: 2px; }
QScrollBar::handle:vertical:hover { background: #00ffcc; }

#InstHead { 
    text-align: left; padding-left: 20px; background: transparent; 
    border: none; color: #888; font-size: 13px; font-weight: bold;
    height: 40px;
}
#InstHead:hover { background: #0a0a0a; color: #aaa; }
#InstHead:checked { 
    color: #00ffcc; 
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00332c, stop:1 #070707);
    border-left: 4px solid #00ffcc; 
}

#ModItem { 
    background: #090909; 
    border-radius: 2px; 
    margin: 1px 10px 1px 20px; 
    border-left: 1px solid #1a1a1a;
}
#ModItem:hover { background: #111; border-left: 1px solid #00ffcc; }
#ModLabel { color: #444; font-size: 10px; font-family: 'Segoe UI'; }
#ModItem:hover #ModLabel { color: #888; }

#ModBtn { background: transparent; color: #222; border: none; font-size: 10px; }
#ModBtn:hover { color: #00ffcc; }

/* КНОПКА СТАРТ */
QPushButton#StartBtn { 
    background: #000; color: #1a1a1a; border: 2px solid #1a1a1a; 
    border-radius: 25px; font: 900 20px 'Segoe UI Black', 'Impact'; 
    height: 50px; padding: 0 40px;
}
QPushButton#StartBtn[active="true"] { color: #00ffcc; border-color: #00ffcc; }
QPushButton#StartBtn[running="true"] { color: #ff3333; border-color: #ff3333; }
QPushButton#StartBtn:hover:enabled { background: #00ffcc; color: black; }
QPushButton#StartBtn[running="true"]:hover { background: #ff3333; color: white; }

/* КВАДРАТНЫЕ КНОПКИ (В ТОМ ЧИСЛЕ ВИДЕОГАЙД) */
QPushButton#SquareBtn { 
    background: #0a0a0a; 
    color: #eee; 
    border: 1px solid #333; 
    border-radius: 5px; 
    padding: 10px; 
    font-weight: bold; 
}
QPushButton#SquareBtn:hover { 
    background: #00ffcc; 
    color: black; 
    border-color: #00ffcc; 
}

QPushButton#RoundBtn { background: black; color: white; border: 1px solid #222; border-radius: 22px; font-weight: bold; }
QPushButton#RoundBtn:hover { border-color: #00ffcc; color: #00ffcc; }

QComboBox { background: #111; color: white; border: 1px solid #333; padding: 5px; border-radius: 5px; }
QLabel { color: #eee; }
"""