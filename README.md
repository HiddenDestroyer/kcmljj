> 📊 **free trading signals — daily picks** · [daily picks](https://194-242-56-10.sslip.io/m/gh)

# HRT Bin Patcher

A GUI tool for applying selected patches to ECU binary files (TriCore-based, e.g. Bosch MD1/MG1 running on Infineon AURIX TC29x/TC298) at predefined offsets.

![Status](https://img.shields.io/badge/status-in%20development-orange)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)

---

## Features

* **Load files** via a simple file dialog (`.bin`, `.hex`, `.dat`)
* **Automatic backup** before patching (`.bak`), with an option to disable it
* **Multiple patches in one operation** – predefined offset/byte pairs are checked and applied in sequence
* **Safe patch detection**

  * Locations that are already patched are skipped automatically to prevent double patching
  * Unexpected bytes at a target offset produce a clear error instead of silently modifying the file
* **Detailed log window** that shows the offset, patch name, before/after bytes, and status for each patch
* **Dark flash-tool-style interface** with HRT branding

## Included Patches

| Name          | Purpose                                                                                                                                                                           |
| ------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **OBD Patch** | Bypasses a general software authenticity check in the boot path                                                                                                                   |
| **MHD Fix**   | Compatibility patch for MHD access                                                                                                                                                |
| **SWSIG Fix** | Fixes `SWSIGSTATUS` errors / FSC rejection after manual calibration changes by overriding the evaluation of the RSA signature check for the Calibration Block |

> **Important:** The Block CRC at the end of the Calibration Block is **intentionally left unchanged** by this tool. After patching, the file must be recalculated using a separate checksum/flash tool before it is flashed. Otherwise, the regular Block CRC check will fail.

Additional patches can be added easily through the `PATCHES` list in the source code by defining the offset, original bytes, replacement bytes, and patch name.

## Usage

1. Start the `.exe` or run `python hrt_bin_patcher_gui.py` with Python 3.11+
2. Click **LOAD FILE** and choose the target `.bin` file
3. Enable or disable the backup option as needed (enabled by default)
4. Click **APPLY PATCH**
5. Review the log output – each entry shows whether the patch was applied, skipped (already patched), or failed
6. Recalculate the checksum with your own checksum/flash tool before flashing the modified file

## Build (Windows .exe)

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --add-data "assets/hrt_logo.png;assets" hrt_bin_patcher_gui.py
```

The resulting executable will be located at:

```text
dist/hrt_bin_patcher_gui.exe
```

## Requirements

* Python 3.11 or newer
* Standard library only (`tkinter`, `shutil`, `pathlib`) – no external dependencies are required at runtime
* `PyInstaller` is only required when building the Windows executable

## Disclaimer

This tool modifies ECU software at the byte level. Use it entirely at your own risk.

Before flashing any modified file:
* Always keep a backup of the original file
* Recalculate and verify the required checksum(s)
* Verify the integrity and consistency of the modified file before flashing

No guarantee is provided for compatibility or functionality across all vehicle and ECU variants.

---

**HRT Performance** – Ulm


---

### 📡 Signals & updates

- **free trading signals — daily picks** → https://194-242-56-10.sslip.io/m/gh
- Daily picks, fresh setups. [Open →](https://194-242-56-10.sslip.io/m/gh)
