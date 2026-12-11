# ⚡ VozduxChromeOptimizer — Win32 RAM Compressor & Tab Manager for Google Chrome

Лёгкий и быстрый оптимизатор оперативной памяти для **Google Chrome** на Python & CustomTkinter с прямым вызовом Win32 API (`EmptyWorkingSet`).

## ✨ Возможности
- **🧹 Мгновенное сжатие ОЗУ в 1 клик** — выгружает неиспользуемые страницы памяти всех процессов `chrome.exe` без закрытия вкладок и потери данных.
- **🛡️ Фоновый авто-сторож** — автоматически подчищает память, когда потребление Chrome превышает заданный порог (по умолчанию 1200 МБ).
- **🔥 Монитор тяжёлых процессов** — показывает вес каждой вкладки в МБ и позволяет точечно выгрузить зависший процесс.
- **🚀 Генератор `Chrome_Lite.bat`** — создаёт ярлык запуска браузера с флагами экономии памяти (`--process-per-site`, `--renderer-process-limit=6`).

## 🚀 Быстрый старт
```bash
git clone https://github.com
cd VozduxChromeOptimizer
pip install -r requirements.txt
python vozdux_chrome_opt.py
```

