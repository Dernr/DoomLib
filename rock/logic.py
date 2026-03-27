import os, json, shutil, subprocess, zipfile, sys
from pathlib import Path

# --- КРИТИЧЕСКИЙ ФИКС ДЛЯ РАБОТЫ .EXE ---
# Эта часть кода определяет, где находится программа.
# Если это .py скрипт — база будет папкой выше.
# Если это .exe файл — база будет там же, где лежит сам файл.
if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).parent.parent

INSTANCES_DIR = BASE_DIR / "instances"
ROCK_DIR = BASE_DIR / "rock"
CORE_DIR = ROCK_DIR / "core"
MAIN_DIR = ROCK_DIR / "main"
CONFIG_FILE = ROCK_DIR / "settings.json"

class DoomBrain:
    def __init__(self):
        # Создаем нужные папки при запуске
        for d in [CORE_DIR, INSTANCES_DIR, MAIN_DIR]: 
            d.mkdir(parents=True, exist_ok=True)
        self.config = self.load_config()
        self.processes = {}
            
    def load_config(self):
        if CONFIG_FILE.exists():
            try: return json.loads(CONFIG_FILE.read_text(encoding='utf-8'))
            except: pass
        return {"lang": "RU", "res": "1280x720", "iwad_path": ""}

    def auto_ingest(self):
        """Умная настройка из папки Загрузки"""
        downloads = Path(os.path.expanduser("~/Downloads"))
        logs = []
        if not downloads.exists(): return logs

        for f in downloads.glob("*.wad"):
            if f.name.lower() in ["doom2.wad", "doom.wad"]:
                target = MAIN_DIR / f.name
                if not target.exists():
                    shutil.copy2(f, target)
                    self.config["iwad_path"] = str(target)
                    self.save_config(self.config)
                    logs.append(("wad", f.name))

        if not (CORE_DIR / "gzdoom.exe").exists():
            for f in downloads.glob("*.zip"):
                if "gzdoom" in f.name.lower():
                    try:
                        with zipfile.ZipFile(f, 'r') as z:
                            z.extractall(CORE_DIR)
                        logs.append(("engine", f.name))
                        break
                    except: pass
        return logs

    def save_config(self, data):
        self.config.update(data)
        CONFIG_FILE.write_text(json.dumps(self.config, indent=4, ensure_ascii=False), encoding='utf-8')

    def is_running(self, name): 
        return name in self.processes and self.processes[name].poll() is None

    def launch(self, name):
        exe = CORE_DIR / "gzdoom.exe"
        iwad = self.config.get("iwad_path", "")
        if not iwad:
            for f in MAIN_DIR.glob("*.wad"):
                if f.name.lower() in ["doom2.wad", "doom.wad"]: iwad = str(f); break

        if not exe.exists() or self.is_running(name): return None
        inst_p = INSTANCES_DIR / name
        save_p = inst_p / "saves"
        save_p.mkdir(exist_ok=True)
        
        mods = []
        for f in sorted(inst_p.iterdir()):
            if f.is_file() and f.suffix.lower() in ['.wad', '.pk3', '.zip']:
                mods.extend(["-file", str(f)])
        
        args = [str(exe), "-savedir", str(save_p)]
        if iwad: args.extend(["-iwad", iwad])
        args.extend(mods)
        
        proc = subprocess.Popen(args, cwd=str(CORE_DIR), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, encoding='utf-8', errors='replace')
        self.processes[name] = proc
        return proc

    def kill(self, name):
        if self.is_running(name): self.processes[name].terminate()

    def get_instances(self): 
        return [d.name for d in INSTANCES_DIR.iterdir() if d.is_dir()]

    def get_mods_in_instance(self, name):
        p = INSTANCES_DIR / name
        return sorted([f.name for f in p.iterdir() if f.is_file() and f.suffix.lower() in ['.wad', '.pk3', '.zip']])

    def get_cover(self, name):
        p = INSTANCES_DIR / name
        for ext in ['.png', '.jpg', '.jpeg']:
            c = p / f"cover{ext}"
            if c.exists(): return str(c)
        return None

    def delete_mod(self, inst, fname):
        p = INSTANCES_DIR / inst / fname
        if p.exists(): os.remove(p); return True
        return False

    def reorder_mod(self, inst, fname, direction):
        p = INSTANCES_DIR / inst
        files = self.get_mods_in_instance(inst)
        if fname not in files: return False
        idx = files.index(fname)
        new_idx = idx + direction
        if 0 <= new_idx < len(files):
            files[idx], files[new_idx] = files[new_idx], files[idx]
            for i, f in enumerate(files):
                old = p / f
                clean = f.split('_', 1)[-1] if '_' in f and f[:2].isdigit() else f
                new = p / f"{str(i+1).zfill(2)}_{clean}"
                if old != new: os.rename(old, new)
            return True
        return False

    def add_mod_to_instance(self, inst, path):
        p = INSTANCES_DIR / inst
        src = Path(path)
        existing = self.get_mods_in_instance(inst)
        target = p / f"{str(len(existing)+1).zfill(2)}_{src.name}"
        try: shutil.copy2(src, target); return True
        except: return False

    def get_resolutions(self): 
        return ["1024x768", "1280x720", "1600x900", "1920x1080"]

    def create_inst(self, n):
        p = INSTANCES_DIR / n
        if not p.exists(): p.mkdir(); (p / "saves").mkdir(exist_ok=True); return True
        return False

    def delete_inst(self, n):
        p = INSTANCES_DIR / n
        if p.exists(): shutil.rmtree(p); return True
        return False