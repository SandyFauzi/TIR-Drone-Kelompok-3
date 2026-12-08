"""Program utama simulasi komunikasi serat optik graded-index dan gerak drone (Kelompok 3, Optika Modern).

Jalankan dari folder utama repositori:
    python main.py --hitung        menghitung tabel, grafik, dan misi Webots ke folder hasil
    python main.py --webots        membuka demonstrasi tiga drone di Webots
    python main.py --uji-webots    menjalankan Webots tanpa jendela sampai demo selesai
"""

import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

# Modul perhitungan berada di folder src dan saling mengimpor dengan nama modulnya langsung.
sys.path.insert(0, str(ROOT/"src"))


def cari_webots():
    calon = [Path(os.environ.get("WEBOTS_HOME", "S:/apps/Webots")),
             Path(os.environ.get("ProgramFiles", "C:/Program Files"))/"Webots"]
    if os.name == "nt":
        import winreg
        for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            for key in (r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
                        r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"):
                try:
                    with winreg.OpenKey(hive, key) as registry:
                        for i in range(winreg.QueryInfoKey(registry)[0]):
                            with winreg.OpenKey(registry, winreg.EnumKey(registry, i)) as item:
                                try:
                                    nama = winreg.QueryValueEx(item, "DisplayName")[0]
                                    if "Webots" in nama:
                                        calon.append(Path(winreg.QueryValueEx(item, "InstallLocation")[0]))
                                except OSError:
                                    continue
                except OSError:
                    continue
    for folder in calon:
        exe = folder/"msys64/mingw64/bin/webots.exe"
        if exe.is_file():
            return exe
    raise FileNotFoundError("Webots belum ditemukan. Isi WEBOTS_HOME dengan lokasi instalasinya.")


def hitung():
    import time
    import matplotlib

    matplotlib.use("Agg")
    from kanal_optik import OPTIK, NUMERIK, TRANSMISI
    from hasil_simulasi import hitung_semua, simpan_hasil
    from visualisasi import simpan_grafik

    mulai = time.perf_counter()
    data, kasus = hitung_semua(OPTIK, NUMERIK, TRANSMISI)
    simpan_hasil(ROOT/"hasil", data, kasus, OPTIK, NUMERIK, TRANSMISI)
    simpan_grafik(ROOT/"hasil/grafik", data, kasus)
    print(data["10.1 Sumber"].to_string(index=False))
    print(f"Perhitungan selesai dalam {time.perf_counter()-mulai:.1f} s.")


def buka_webots(uji=False):
    if not (ROOT/"hasil/misi_webots.json").is_file():
        hitung()
    exe = cari_webots()
    env = os.environ.copy()
    env["PATH"] = str(Path(sys.executable).parent)+os.pathsep+env.get("PATH", "")
    env["PYTHONUTF8"] = "1"
    env["WEBOTS_HOME"] = str(exe.parents[3])
    args = [str(exe), "--mode=fast" if uji else "--mode=realtime"]
    if uji:
        env["OPTIK_AUTOQUIT"] = "1"
        args += ["--batch", "--minimize", "--stdout", "--stderr"]
    args.append(str(ROOT/"webots/worlds/komunikasi_drone.wbt"))
    return subprocess.call(args, env=env, cwd=ROOT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hitung", action="store_true")
    parser.add_argument("--webots", action="store_true")
    parser.add_argument("--uji-webots", action="store_true")
    arg = parser.parse_args()
    if arg.hitung:
        hitung()
    if arg.webots or arg.uji_webots:
        return buka_webots(arg.uji_webots)
    if not arg.hitung:
        parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
