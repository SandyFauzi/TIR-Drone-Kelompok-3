import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from kanal_optik import OPTIK, NUMERIK, TRANSMISI, kasus_webots, simulasi, uji_numerik
from protokol import baca_paket, buat_paket, crc8


def uji_protokol():
    assert crc8(b"123456789") == 0xF4
    for nomor, kode in enumerate([1, 2, 3, 4, 1, 0]):
        bit = buat_paket(nomor, kode)
        assert baca_paket(bit) == {"nomor": nomor, "kode": kode, "crc_ok": True}
        for index in range(24):
            rusak = bit.copy()
            rusak[index] ^= 1
            assert not baca_paket(rusak)["crc_ok"]


def uji_optik():
    uji_numerik(OPTIK, NUMERIK, TRANSMISI)
    kasus = kasus_webots(OPTIK, NUMERIK, TRANSMISI)
    assert [h["ringkasan"]["Paket diterima"] for h in kasus.values()] == [6, 0, 6]
    for sumber in ("Laser", "Putih"):
        awal = kasus["laser" if sumber == "Laser" else "putih"]
        daya = simulasi(sumber, {**OPTIK, "daya_tx_dbm": 3.0}, NUMERIK, TRANSMISI)
        assert abs(daya["frame"]["daya_rx_dbm"]-awal["frame"]["daya_rx_dbm"]-3) < 1e-10
        assert np.array_equal(daya["frame"]["bit_rx"], awal["frame"]["bit_rx"])
        putus = simulasi(sumber, {**OPTIK, "sudut_udara_deg": 15.0}, NUMERIK, TRANSMISI)
        assert not putus["frame"]["link_ok"]
        assert putus["frame"]["salah_bit"] is None
        assert not any(p["diterima"] for p in putus["paket"])
        redup = simulasi(sumber, {**OPTIK, "daya_tx_dbm": -30.0}, NUMERIK, TRANSMISI)
        assert not any(p["diterima"] for p in redup["paket"])


def uji_log_webots(folder):
    folder = Path(folder)
    for key, jumlah, basis in [("laser", 6, -4.0), ("putih", 0, 0.0), ("putih_lambat", 6, 4.0)]:
        path = folder/(key+"_gerak.csv")
        if not path.is_file():
            raise FileNotFoundError("Log Webots belum tersedia. Jalankan demonstrasi sampai selesai.")
        data = pd.read_csv(path)
        paket = pd.read_csv(folder/(key+"_perintah.csv"))
        akhir = json.loads((folder/(key+"_selesai.json")).read_text(encoding="utf-8"))
        assert len(data) >= 300 and data["t_s"].max() >= 36
        assert np.isfinite(data.to_numpy()).all()
        assert (data.loc[data["t_s"] >= 5, "z_m"] > 1.3).all()
        assert data[["roll_rad", "pitch_rad"]].abs().max().max() < 0.30
        assert paket["diterima"].sum() == jumlah == akhir["paket_diterima"]
        assert np.linalg.norm(np.array(akhir["posisi_akhir_m"])-akhir["target_akhir_m"]) < 0.02
        if jumlah == 0:
            assert np.hypot(data["x_m"]-basis, data["y_m"]).max() < 0.02
        else:
            assert data["x_m"].max()-data["x_m"].min() > 1.1
            assert data["y_m"].max()-data["y_m"].min() > 1.1


if __name__ == "__main__":
    uji_protokol()
    uji_optik()
    uji_log_webots(ROOT/"hasil/webots")
    print("Uji optik, protokol, dan log dinamika Webots lulus.")
