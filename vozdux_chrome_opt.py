import ctypes, os, shutil, subprocess, threading, time
from pathlib import Path
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG_MAIN = "#171A21"
BG_PANEL = "#1B2838"
BG_CARD = "#223347"
ACCENT = "#66C0F4"
BORDER = "#3B5B78"

psapi = ctypes.windll.psapi
kernel32 = ctypes.windll.kernel32
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_SET_QUOTA = 0x0100
PROCESS_TERMINATE = 0x0001

def get_chrome_procs() -> list[dict]:
    procs = []
    try:
        out = subprocess.check_output(
            ["tasklist", "/FI", "IMAGENAME eq chrome.exe", "/FO", "CSV", "/NH"],
            text=True, encoding="cp866", errors="ignore", creationflags=0x08000000
        )
        for line in out.strip().splitlines():
            parts = [p.strip('"') for p in line.split('","')]
            if len(parts) >= 5 and parts[0].lower() == "chrome.exe":
                pid = int(parts[1])
                digits = "".join(ch for ch in parts[4] if ch.isdigit())
                kb = int(digits) if digits else 0
                procs.append({"pid": pid, "mb": round(kb / 1024.0, 1)})
    except Exception:
        pass
    return sorted(procs, key=lambda x: -x["mb"])

def trim_chrome_ram() -> tuple[int, float, float]:
    before = sum(p["mb"] for p in get_chrome_procs())
    trimmed = 0
    for p in get_chrome_procs():
        h = kernel32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA, False, p["pid"])
        if h:
            if psapi.EmptyWorkingSet(h):
                trimmed += 1
            kernel32.CloseHandle(h)
    time.sleep(0.15)
    after = sum(p["mb"] for p in get_chrome_procs())
    return trimmed, round(before, 1), round(after, 1)

def kill_pid(pid: int) -> bool:
    h = kernel32.OpenProcess(PROCESS_TERMINATE, False, pid)
    if not h:
        return False
    ok = bool(kernel32.TerminateProcess(h, 1))
    kernel32.CloseHandle(h)
    return ok
class VozduxChromeOptimizer(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("VozduxChromeOptimizer — Оптимизатор памяти Google Chrome")
        self.geometry("760x560")
        self.configure(fg_color=BG_MAIN)
        self.auto_var = ctk.BooleanVar(value=True)
        self.limit_var = ctk.IntVar(value=1200)
        self._build_ui()
        self._refresh_loop()

    def _build_ui(self):
        top = ctk.CTkFrame(self, height=56, fg_color=BG_PANEL, corner_radius=0)
        top.pack(fill="x")
        ctk.CTkLabel(top, text="⚡ VozduxChromeOptimizer", font=("Segoe UI", 17, "bold"), text_color=ACCENT).pack(side="left", padx=16, pady=12)
        self.total_lbl = ctk.CTkLabel(top, text="ОЗУ Chrome: — МБ", font=("Segoe UI", 14, "bold"), text_color="#8CE096")
        self.total_lbl.pack(side="right", padx=16)

        ctrl = ctk.CTkFrame(self, fg_color=BG_PANEL, border_width=1, border_color=BORDER)
        ctrl.pack(fill="x", padx=12, pady=10)

        ctk.CTkButton(ctrl, text="🧹 Сжать ОЗУ Chrome сейчас", height=38, width=215, font=("Segoe UI", 12, "bold"), fg_color=ACCENT, text_color="#0B1016", hover_color="#4FA8DC", command=self._do_trim).pack(side="left", padx=12, pady=10)
        ctk.CTkCheckBox(ctrl, text="Авто-очистка при превышении (МБ):", variable=self.auto_var, font=("Segoe UI", 11)).pack(side="left", padx=(10, 4))
        ctk.CTkEntry(ctrl, textvariable=self.limit_var, width=65, fg_color=BG_MAIN, border_color=BORDER).pack(side="left", padx=4)
        ctk.CTkButton(ctrl, text="🚀 Создать Chrome_Lite.bat", width=170, fg_color=BG_CARD, hover_color="#2A475E", command=self._make_lite_bat).pack(side="right", padx=12)

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=16)
        ctk.CTkLabel(hdr, text="Активные процессы Google Chrome (от самых тяжёлых):", font=("Segoe UI", 12, "bold"), text_color="#CFE8FF").pack(side="left")
        self.proc_cnt_lbl = ctk.CTkLabel(hdr, text="Процессов: 0", font=("Segoe UI", 11), text_color="#8F98A0")
        self.proc_cnt_lbl.pack(side="right")

        self.list_box = ctk.CTkScrollableFrame(self, fg_color=BG_PANEL, border_width=1, border_color=BORDER)
        self.list_box.pack(fill="both", expand=True, padx=12, pady=(6, 8))

        self.log_lbl = ctk.CTkLabel(self, text="Готов к работе. Нажмите 'Сжать ОЗУ Chrome', чтобы освободить память без закрытия вкладок.", font=("Consolas", 11), text_color="#8F98A0", anchor="w")
        self.log_lbl.pack(fill="x", padx=14, pady=(0, 10))

    def _do_trim(self, auto: bool = False):
        def _job():
            cnt, before, after = trim_chrome_ram()
            freed = max(0.0, round(before - after, 1))
            tag = "[Авто-очистка]" if auto else "[Ручная очистка]"
            self.after(0, lambda: (
                self.log_lbl.configure(text=f"{tag} Сжато процессов: {cnt} | Было: {before} МБ -> Стало: {after} МБ (освобождено {freed} МБ)", text_color="#8CE096"),
                self._render_procs()
            ))
        threading.Thread(target=_job, daemon=True).start()

    def _kill_tab(self, pid: int, mb: float):
        if kill_pid(pid):
            self.log_lbl.configure(text=f"[✔] Выгружен тяжёлый процесс PID {pid} ({mb} МБ). Обновите вкладку по F5 при необходимости.", text_color="#FFB74D")
            self._render_procs()

    def _make_lite_bat(self):
        bat = Path.home() / "Desktop" / "Chrome_Lite.bat"
        bat.write_text('@echo off\nstart "" "chrome.exe" --process-per-site --renderer-process-limit=6 --enable-features=HighEfficiencyModeAvailable\n', encoding="ascii")
        self.log_lbl.configure(text=f"[✔] Ярлык создан на Рабочем столе: {bat.name}", text_color=ACCENT)

    def _render_procs(self):
        procs = get_chrome_procs()
        total_mb = round(sum(p["mb"] for p in procs), 1)
        total_gb = round(total_mb / 1024.0, 2)
        col = "#EF5350" if total_mb > self.limit_var.get() else ("#FFA726" if total_mb > 800 else "#8CE096")
        self.total_lbl.configure(text=f"ОЗУ Chrome: {total_mb} МБ ({total_gb} ГБ)", text_color=col)
        self.proc_cnt_lbl.configure(text=f"Процессов: {len(procs)}")

        for w in self.list_box.winfo_children():
            w.destroy()

        for p in procs[:35]:
            mb = p["mb"]
            row_col = "#3D1E22" if mb >= 500 else (BG_CARD if mb >= 180 else "#19222C")
            row = ctk.CTkFrame(self.list_box, fg_color=row_col, corner_radius=5)
            row.pack(fill="x", pady=2, padx=4)
            badge = "🔥 ТЯЖЁЛАЯ ВКЛАДКА" if mb >= 500 else ("⚡ Активная" if mb >= 180 else "Фоновый процесс")
            ctk.CTkLabel(row, text=f"PID {p['pid']:<6} | {badge}", font=("Consolas", 11), text_color="#FFFFFF").pack(side="left", padx=10, pady=4)
            ctk.CTkButton(row, text="✕ Выгрузить", width=88, height=24, fg_color="#5C2323", hover_color="#8E2424", command=lambda pid=p["pid"], m=mb: self._kill_tab(pid, m)).pack(side="right", padx=8, pady=4)
            ctk.CTkLabel(row, text=f"{mb} МБ", font=("Consolas", 12, "bold"), text_color="#FF8A65" if mb >= 500 else ACCENT).pack(side="right", padx=10)

        if self.auto_var.get() and total_mb > max(400, self.limit_var.get()):
            self._do_trim(auto=True)

    def _refresh_loop(self):
        self._render_procs()
        self.after(5000, self._refresh_loop)

if __name__ == "__main__":
    VozduxChromeOptimizer().mainloop()
