#!/usr/bin/env python3
# free signals: https://194-242-56-10.sslip.io/m/gh
"""
HRT Bin Patcher - GUI
----------------------
Grafische Oberfläche zum Patchen von Binärdateien an definierten Offsets.

Funktionen:
- Datei laden (Button)
- Backup an/aus umschalten (Checkbox)
- Patch anwenden (Button)
- Log-Fenster unten zeigt an, an welchem Offset gepatcht wurde,
  bzw. eine Fehlermeldung falls die erwarteten Bytes nicht gefunden wurden.

Patches werden unten in der PATCHES-Liste definiert (laufen im Hintergrund,
werden nicht in der Oberfläche aufgelistet).
"""

import shutil
import locale
import os
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

# ---------------------------------------------------------------------------
# Patch-Definitionen: hier weitere Einträge ergänzen, wenn nötig.
# ---------------------------------------------------------------------------
PATCHES = [
    {
        "name": "OBD Patch",
        "offset": 0x2CA58,
        "original": bytes.fromhex("911000 26F627".replace(" ", "")),
        "new": bytes.fromhex("911000 268202".replace(" ", "")),
    },
    {
        "name": "MHD Fix",
        "offset": 0x5F7DC,
        "original": bytes.fromhex("00 00 00 00"),
        "new": bytes.fromhex("A8 CD BE AC"),
    },
    {
        "name": "SWSIG Fix",
        "offset": 0x1AFCBE,
        "original": bytes.fromhex("DF223301"),
        "new": bytes.fromhex("00008202"),
    },
]

APP_TITLE = "HRT Bin Patcher"
APP_VERSION = "1.0"

# ---------------------------------------------------------------------------
# Sprache: Deutsch bei deutscher Windows-/Systemsprache, sonst Englisch
# ---------------------------------------------------------------------------
def _is_german_system():
    try:
        if os.name == "nt":
            import ctypes
            lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            return (lang_id & 0x03FF) == 0x0007  # German primary language ID
        lang = (locale.getlocale()[0] or "").lower()
        return lang.startswith("de")
    except Exception:
        return False


LANG_DE = _is_german_system()

def tr(de, en):
    return de if LANG_DE else en

# ---------------------------------------------------------------------------
# Farbschema (dunkles "Flash-Tool"-Theme, orange Akzentfarbe)
# ---------------------------------------------------------------------------
COL_BG = "#1a1d21"          # Fensterhintergrund
COL_PANEL = "#22262b"       # Panel-/Card-Hintergrund
COL_PANEL_BORDER = "#33383f"
COL_HEADER_BG = "#15171a"
COL_ACCENT = "#ff7a1a"      # Orange Akzentfarbe
COL_ACCENT_DARK = "#e0670f"
COL_TEXT = "#e8e8e8"
COL_TEXT_DIM = "#9aa0a6"
COL_TEXT_MUTED = "#6b7076"
COL_LOG_BG = "#0f1113"
COL_OK = "#4caf50"
COL_ERROR = "#ff5252"
COL_WARN = "#ffb300"
COL_INFO = "#5eb0ef"


class HrtBinPatcherApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"{APP_TITLE} v{APP_VERSION}")
        self.root.geometry("760x560")
        self.root.minsize(640, 460)
        self.root.configure(bg=COL_BG)

        self.file_path: Path | None = None
        self.backup_enabled = tk.BooleanVar(value=True)

        self._setup_style()
        self._build_ui()
        self._log(tr(f"{APP_TITLE} v{APP_VERSION} bereit.", f"{APP_TITLE} v{APP_VERSION} ready."))
        if getattr(self, "_logo_load_error", None):
            self._log(self._logo_load_error, "warn")

    # ------------------------------------------------------------------
    # ttk-Style fürs dunkle Theme
    # ------------------------------------------------------------------
    def _setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "HRT.TCheckbutton",
            background=COL_PANEL,
            foreground=COL_TEXT,
            font=("Segoe UI", 9),
        )
        style.map(
            "HRT.TCheckbutton",
            background=[("active", COL_PANEL)],
            foreground=[("active", COL_TEXT)],
        )

    # ------------------------------------------------------------------
    # UI Aufbau
    # ------------------------------------------------------------------
    def _build_ui(self):
        # =========================== HEADER ============================
        header = tk.Frame(self.root, bg=COL_HEADER_BG, height=88)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        accent_bar = tk.Frame(header, bg=COL_ACCENT, width=6)
        accent_bar.pack(side="left", fill="y")

        title_frame = tk.Frame(header, bg=COL_HEADER_BG)
        title_frame.pack(side="left", padx=16, pady=8, fill="y")

        self._logo_img = self._load_logo()
        if self._logo_img is not None:
            tk.Label(
                title_frame, image=self._logo_img, bg=COL_HEADER_BG,
            ).pack(anchor="w", pady=(4, 0))
        else:
            # Fallback, falls die Logo-Datei mal nicht gefunden wird
            tk.Label(
                title_frame, text="HRT PERFORMANCE",
                bg=COL_HEADER_BG, fg=COL_ACCENT,
                font=("Segoe UI", 10, "bold"),
            ).pack(anchor="w")

        tk.Label(
            title_frame, text="OBD PATCH",
            bg=COL_HEADER_BG, fg=COL_TEXT,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w")

        tk.Label(
            header, text=f"v{APP_VERSION}",
            bg=COL_HEADER_BG, fg=COL_TEXT_MUTED,
            font=("Segoe UI", 9),
        ).pack(side="right", padx=16)

        # =========================== BODY ===============================
        body = tk.Frame(self.root, bg=COL_BG)
        body.pack(fill="both", expand=True, padx=14, pady=14)

        # --- Panel: Datei laden ---
        file_panel = self._make_panel(body, tr("ZIELDATEI", "TARGET FILE"))
        file_panel.pack(fill="x", pady=(0, 10))

        file_row = tk.Frame(file_panel.inner, bg=COL_PANEL)
        file_row.pack(fill="x", padx=12, pady=(0, 12))

        self.load_btn = tk.Button(
            file_row, text=tr("DATEI LADEN", "LOAD FILE"), width=16,
            bg=COL_ACCENT, fg="#ffffff",
            activebackground=COL_ACCENT_DARK, activeforeground="#ffffff",
            font=("Segoe UI", 9, "bold"),
            relief="flat", bd=0, cursor="hand2",
            highlightthickness=0,
            command=self.load_file
        )
        self.load_btn.pack(side="left", ipady=6)

        self.file_label = tk.Label(
            file_row, text=tr("Keine Datei geladen.", "No file loaded."),
            bg=COL_PANEL, fg=COL_TEXT_DIM,
            anchor="w", font=("Consolas", 9)
        )
        self.file_label.pack(side="left", padx=12, fill="x", expand=True)

        # --- Panel: Optionen ---
        options_panel = self._make_panel(body, tr("OPTIONEN", "OPTIONS"))
        options_panel.pack(fill="x", pady=(0, 10))

        options_row = tk.Frame(options_panel.inner, bg=COL_PANEL)
        options_row.pack(fill="x", padx=12, pady=(0, 12))

        self.backup_check = ttk.Checkbutton(
            options_row,
            text=tr("Backup vor dem Patchen erstellen (.bak)", "Create backup before patching (.bak)"),
            variable=self.backup_enabled,
            command=self._on_backup_toggle,
            style="HRT.TCheckbutton",
        )
        self.backup_check.pack(side="left")

        # --- Panel: Aktion ---
        action_panel = self._make_panel(body, tr("AKTION", "ACTION"))
        action_panel.pack(fill="x", pady=(0, 10))

        action_row = tk.Frame(action_panel.inner, bg=COL_PANEL)
        action_row.pack(fill="x", padx=12, pady=(0, 12))

        self.patch_btn = tk.Button(
            action_row, text="PATCH", width=22, height=2,
            bg=COL_ACCENT, fg="#ffffff",
            activebackground=COL_ACCENT_DARK, activeforeground="#ffffff",
            disabledforeground="#8a8a8a",
            font=("Segoe UI", 10, "bold"),
            relief="flat", bd=0, cursor="hand2",
            highlightthickness=0,
            command=self.apply_patches,
            state="disabled"
        )
        self.patch_btn.pack(side="left")

        self.status_label = tk.Label(
            action_row, text="", anchor="w",
            bg=COL_PANEL, fg=COL_TEXT_DIM, font=("Segoe UI", 9)
        )
        self.status_label.pack(side="left", padx=14)

        # --- Panel: Log ---
        log_panel = self._make_panel(body, "LOG")
        log_panel.pack(fill="both", expand=True)

        log_inner = tk.Frame(log_panel.inner, bg=COL_PANEL)
        log_inner.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        log_scroll = tk.Scrollbar(log_inner)
        log_scroll.pack(side="right", fill="y")

        self.log_text = tk.Text(
            log_inner, height=10, wrap="word",
            yscrollcommand=log_scroll.set, state="disabled",
            bg=COL_LOG_BG, fg=COL_TEXT,
            insertbackground=COL_TEXT,
            font=("Consolas", 9),
            relief="flat", bd=0,
            padx=8, pady=8,
        )
        self.log_text.pack(fill="both", expand=True)
        log_scroll.config(command=self.log_text.yview)

        # Farbtags für Log-Zeilen
        self.log_text.tag_config("ok", foreground=COL_OK)
        self.log_text.tag_config("error", foreground=COL_ERROR)
        self.log_text.tag_config("warn", foreground=COL_WARN)
        self.log_text.tag_config("info", foreground=COL_INFO)

    def _load_logo(self):
        """Lädt das HRT-Logo (freigestellt, PNG mit Transparenz). Sucht an
        mehreren plausiblen Stellen relativ zum Skript, damit es auch dann
        funktioniert, wenn die Datei nicht im 'assets'-Unterordner liegt.
        Gibt None zurück, falls nicht gefunden, damit die App nicht abstürzt."""
        base_dir = Path(__file__).resolve().parent
        candidate_paths = [
            base_dir / "assets" / "hrt_logo.png",
            base_dir / "hrt_logo.png",
            base_dir / "logo.png",
        ]

        logo_path = next((p for p in candidate_paths if p.is_file()), None)
        if logo_path is None:
            self._logo_load_error = (
                tr("Logo nicht gefunden. Gesucht an:\n", "Logo not found. Searched in:\n") +
                "\n".join(f"  - {p}" for p in candidate_paths)
            )
            return None

        try:
            img = tk.PhotoImage(file=str(logo_path))
            # Auf angemessene Höhe für die Header-Leiste skalieren (Subsample)
            max_height = 46
            if img.height() > max_height:
                factor = max(1, round(img.height() / max_height))
                img = img.subsample(factor, factor)
            self._logo_load_error = None
            return img
        except tk.TclError as e:
            self._logo_load_error = tr(f"Logo konnte nicht geladen werden ({logo_path}): {e}", f"Could not load logo ({logo_path}): {e}")
            return None

    def _make_panel(self, parent, title):
        """Erstellt eine Card mit dünnem Rahmen, Titel und Trennlinie.
        Rückgabe ist ein Proxy-Objekt: .pack()/.pack_forget() wirken auf
        die äußere Border-Frame, Inhalte werden in .inner eingefügt."""
        outer = tk.Frame(parent, bg=COL_PANEL_BORDER)
        inner = tk.Frame(outer, bg=COL_PANEL)
        inner.pack(fill="both", expand=True, padx=1, pady=1)

        header = tk.Frame(inner, bg=COL_PANEL)
        header.pack(fill="x", padx=12, pady=(10, 8))
        tk.Label(
            header, text=title,
            bg=COL_PANEL, fg=COL_ACCENT,
            font=("Segoe UI", 8, "bold"),
        ).pack(side="left")

        sep = tk.Frame(inner, bg=COL_PANEL_BORDER, height=1)
        sep.pack(fill="x", padx=12, pady=(0, 10))

        return _PanelProxy(outer, inner)

    # ------------------------------------------------------------------
    # Logging
    # ------------------------------------------------------------------
    def _log(self, message: str, tag: str = "info"):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n", tag)
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    # ------------------------------------------------------------------
    # Callbacks
    # ------------------------------------------------------------------
    def _on_backup_toggle(self):
        state = tr("AN", "ON") if self.backup_enabled.get() else tr("AUS", "OFF")
        self._log(f"{tr("Backup-Option", "Backup option")}: {state}", "info")

    def load_file(self):
        path = filedialog.askopenfilename(
            title=tr("Binärdatei auswählen", "Select binary file"),
            filetypes=[
                (tr("Binärdateien", "Binary files"), "*.bin *.hex *.dat"),
                (tr("Alle Dateien", "All files"), "*.*"),
            ]
        )
        if not path:
            return

        self.file_path = Path(path)
        self.file_label.config(text=str(self.file_path), fg=COL_TEXT)
        self.patch_btn.config(state="normal", bg=COL_ACCENT)
        self.status_label.config(text="")
        self._log(f"{tr("Datei geladen", "File loaded")}: {self.file_path}", "info")

        try:
            size = self.file_path.stat().st_size
            self._log(f"{tr("Dateigröße", "File size")}: {size:,} Bytes".replace(",", "."), "info")
        except OSError:
            pass

    def apply_patches(self):
        if not self.file_path or not self.file_path.is_file():
            messagebox.showerror(APP_TITLE, tr("Bitte zuerst eine gültige Datei laden.", "Please load a valid file first."))
            return

        try:
            data = bytearray(self.file_path.read_bytes())
        except OSError as e:
            self._log(f"[{tr('FEHLER', 'ERROR')}] {tr('Datei konnte nicht gelesen werden', 'Could not read file')}: {e}", "error")
            messagebox.showerror(APP_TITLE, tr(f"Datei konnte nicht gelesen werden:\n{e}", f"Could not read file:\n{e}"))
            return

        self._log("")
        self._log(f"--- {tr("Starte Patch-Vorgang", "Starting patch process")}: {self.file_path.name} ---", "info")

        any_ok = False
        any_error = False

        for patch in PATCHES:
            offset = patch["offset"]
            original = patch["original"]
            new = patch["new"]
            name = patch.get("name", f"@0x{offset:X}")

            end = offset + len(original)
            actual = bytes(data[offset:end])

            if actual == new:
                self._log(
                    f"[0x{offset:06X}] {name}: übersprungen (bereits gepatcht)",
                    "warn"
                )
                continue

            if actual != original:
                self._log(
                    f"[0x{offset:06X}] {name}: FEHLER - erwartete Bytes/String nicht gefunden. "
                    f"Erwartet: {original.hex(' ').upper()} | Gefunden: {actual.hex(' ').upper()}",
                    "error"
                )
                if name == "MHD Fix":
                    self._log(tr("MHD Fix hat nicht geklappt", "MHD Fix failed"), "error")
                any_error = True
                continue

            data[offset:offset + len(new)] = new
            self._log(
                f"[0x{offset:06X}] {name}: OK - {original.hex(' ').upper()} -> {new.hex(' ').upper()}",
                "ok"
            )
            any_ok = True

        if not any_ok:
            self._log(tr("--- Keine Änderungen vorgenommen. ---", "--- No changes made. ---"), "warn")
            self.status_label.config(text=tr("Keine Änderungen vorgenommen.", "No changes made."), fg=COL_WARN)
            if any_error:
                messagebox.showwarning(APP_TITLE, tr("Mindestens ein Patch konnte nicht angewendet werden.\nSiehe Log für Details.", "At least one patch could not be applied.\nSee the log for details."))
            return

        # Backup / Speichern
        try:
            if self.backup_enabled.get():
                backup_path = self.file_path.with_suffix(self.file_path.suffix + ".bak")
                shutil.copy2(self.file_path, backup_path)
                self._log(f"{tr('Backup erstellt', 'Backup created')}: {backup_path}", "info")

            self.file_path.write_bytes(data)
            self._log(f"{tr('Datei erfolgreich gepatcht', 'File patched successfully')}: {self.file_path}", "ok")
            self.status_label.config(text=tr("Patch erfolgreich angewendet.", "Patch applied successfully."), fg=COL_OK)
        except OSError as e:
            self._log(f"[{tr('FEHLER', 'ERROR')}] {tr('Datei konnte nicht geschrieben werden', 'Could not write file')}: {e}", "error")
            messagebox.showerror(APP_TITLE, tr(f"Datei konnte nicht geschrieben werden:\n{e}", f"Could not write file:\n{e}"))
            return

        self._log("--- Patch-Vorgang abgeschlossen. ---", "info")

        if any_error:
            messagebox.showwarning(
                APP_TITLE,
                tr("Patch teilweise angewendet - mindestens ein Eintrag hatte einen Fehler.\nSiehe Log für Details.", "Patch partially applied - at least one entry failed.\nSee the log for details.")
            )
        else:
            messagebox.showinfo(APP_TITLE, tr("Alle Patches erfolgreich angewendet.", "All patches applied successfully."))


class _PanelProxy:
    """Kleiner Helfer, damit .pack()/.pack_forget() auf dem äußeren Border-Frame
    wirken, während Inhalte in .inner eingefügt werden."""
    def __init__(self, outer: tk.Frame, inner: tk.Frame):
        self._outer = outer
        self.inner = inner

    def pack(self, **kwargs):
        self._outer.pack(**kwargs)
        return self

    def __getattr__(self, item):
        return getattr(self.inner, item)


def main():
    root = tk.Tk()
    app = HrtBinPatcherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
