from functools import lru_cache
from pathlib import Path
import json

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.signal import fftconvolve

from protokol import BIT_PER_PAKET, PANJANG_PREAMBULE, PERINTAH, URUTAN_MISI, baca_paket, bit_misi

C = 299_792_458.0

OPTIK = {
    "panjang_km": 0.20, "radius_core_um": 25.0, "delta": 0.01,
    "daya_tx_dbm": 0.0, "atenuasi_db_km": 3.0, "rugi_tetap_db": 1.0,
    "sensitivitas_dbm": -20.0, "sudut_udara_deg": 2.0, "kopling_maks": 0.8,
    "laser_pusat_nm": 550.0, "laser_sigma_nm": 1.0,
    "putih_min_nm": 400.0, "putih_maks_nm": 700.0, "profil": "graded",
}
NUMERIK = {"jumlah_lambda": 256, "jumlah_sinar": 32, "sampel_per_bit": 128,
           "rtol_ode": 1e-11, "langkah_maks_ode": 0.5}
TRANSMISI = {"bitrate_mbps": 100.0, "jumlah_bit": 256, "seed": 3}


def periksa_parameter(o, n, t):
    angka = [v for v in o.values() if isinstance(v, (int, float))] + list(n.values()) + list(t.values())
    if not all(np.isfinite(v) for v in angka):
        raise ValueError("Parameter angka harus hingga.")
    if o["panjang_km"] <= 0 or o["radius_core_um"] <= 0:
        raise ValueError("Panjang dan radius inti harus positif.")
    if o["profil"] not in ("graded", "step") or not 0 < o["delta"] <= 0.02:
        raise ValueError("Profil harus graded atau step dengan 0 < delta <= 0,02.")
    if not 0 < o["kopling_maks"] <= 1 or not 0 <= o["sudut_udara_deg"] < 90:
        raise ValueError("Kopling harus dalam (0, 1] dan sudut dalam [0, 90).")
    if min(o["atenuasi_db_km"], o["rugi_tetap_db"]) < 0:
        raise ValueError("Redaman tidak boleh negatif.")
    if not 0 < o["laser_sigma_nm"] <= 10:
        raise ValueError("Sigma spektrum laser harus dalam (0, 10] nm.")
    if not 400 <= o["laser_pusat_nm"] - 5*o["laser_sigma_nm"] < o["laser_pusat_nm"] + 5*o["laser_sigma_nm"] <= 700:
        raise ValueError("Spektrum laser harus berada di antara 400 dan 700 nm.")
    if not 400 <= o["putih_min_nm"] < o["putih_maks_nm"] <= 700:
        raise ValueError("Spektrum putih harus berada di antara 400 dan 700 nm.")
    for key, minimum in [("jumlah_lambda", 16), ("jumlah_sinar", 8), ("sampel_per_bit", 16)]:
        if n[key] < minimum or int(n[key]) != n[key]:
            raise ValueError(f"{key} harus bulat dan minimal {minimum}.")
    if min(n["rtol_ode"], n["langkah_maks_ode"], t["bitrate_mbps"]) <= 0:
        raise ValueError("Toleransi, langkah ODE, dan bitrate harus positif.")
    if t["jumlah_bit"] < 256 or int(t["jumlah_bit"]) != t["jumlah_bit"]:
        raise ValueError("Jumlah bit harus bulat dan minimal 256.")
    if t["seed"] < 0 or int(t["seed"]) != t["seed"]:
        raise ValueError("Seed harus bilangan bulat tidak negatif.")


def indeks_silica(lambda_nm):
    lam = np.asarray(lambda_nm, dtype=float)/1000
    b = np.array([0.6961663, 0.4079426, 0.8974794])
    c = np.array([0.0684043, 0.1162414, 9.896161])**2
    x = lam[..., None]
    indeks = np.sqrt(1 + np.sum(b*x*x/(x*x-c), axis=-1))
    turunan = np.sum(-2*b*x*c/(x*x-c)**2, axis=-1)/(2*indeks)
    return indeks, indeks-lam*turunan


def grid_spektrum(sumber, o, jumlah):
    if sumber == "Laser":
        lo = o["laser_pusat_nm"]-5*o["laser_sigma_nm"]
        hi = o["laser_pusat_nm"]+5*o["laser_sigma_nm"]
    elif sumber == "Putih":
        lo, hi = o["putih_min_nm"], o["putih_maks_nm"]
    else:
        raise ValueError("Sumber harus Laser atau Putih.")
    delta_lambda = (hi-lo)/jumlah
    lam = lo+(np.arange(jumlah)+0.5)*delta_lambda
    rapat_daya = np.ones(jumlah)
    if sumber == "Laser":
        rapat_daya = np.exp(-0.5*((lam-o["laser_pusat_nm"])/o["laser_sigma_nm"])**2)
    bobot = rapat_daya*delta_lambda
    return lam, bobot/bobot.sum()


def geometri_optik(lambda_nm, o):
    indeks, grup = indeks_silica(lambda_nm)
    cladding = indeks*np.sqrt(1-2*o["delta"])
    na = indeks*np.sqrt(2*o["delta"])
    penerimaan = np.degrees(np.arcsin(na))
    kritis = np.degrees(np.arcsin(cladding/indeks))
    v_number = 2*np.pi*o["radius_core_um"]*1000*na/np.asarray(lambda_nm)
    return {"n_core": indeks, "n_cladding": cladding, "n_grup": grup,
            "NA": na, "sudut_penerimaan_deg": penerimaan,
            "sudut_kritis_deg": kritis, "V": v_number}


def efisiensi_kopling(lambda_nm, o):
    batas = geometri_optik(lambda_nm, o)["sudut_penerimaan_deg"]
    sudut = o["sudut_udara_deg"]
    return np.where(sudut < batas, o["kopling_maks"]*np.exp(-2*(sudut/batas)**2), 0.0)


def ruas_kanan_sinar(s, keadaan, delta):
    rho, v, tau = keadaan
    profil = 1-2*delta*rho*rho
    percepatan = -2*delta*rho*(1+v*v)/profil
    waktu = np.sqrt(profil*(1+v*v))
    return [v, percepatan, waktu]


def kembali_ke_sumbu(s, keadaan):
    return keadaan[0]


kembali_ke_sumbu.direction = -1
kembali_ke_sumbu.terminal = True


@lru_cache(maxsize=12)
def integrasi_keluarga_sinar(delta, jumlah_sinar, rtol, langkah_maks):
    u2 = (np.arange(jumlah_sinar)+0.5)/jumlah_sinar
    hasil = []
    for kuadrat_amplitudo in u2:
        v_awal = np.sqrt(2*delta*kuadrat_amplitudo/(1-2*delta*kuadrat_amplitudo))
        solusi = solve_ivp(
            lambda s, keadaan: ruas_kanan_sinar(s, keadaan, delta),
            (0, 4/np.sqrt(delta)), [0.0, v_awal, 0.0],
            method="DOP853", events=kembali_ke_sumbu, dense_output=True,
            rtol=rtol, atol=rtol*0.01, max_step=langkah_maks,
        )
        if not solusi.success or len(solusi.t_events[0]) != 1:
            raise RuntimeError("Integrasi sinar gagal menemukan akhir setengah siklus.")
        hasil.append(solusi)
    return u2, hasil


def waktu_sinar(lambda_nm, o, n):
    if o.get("profil", "graded") == "step":
        u2 = (np.arange(n["jumlah_sinar"])+0.5)/n["jumlah_sinar"]
        q = np.sqrt(1-2*o["delta"]*u2)
        return o["panjang_km"]*1000*indeks_silica(lambda_nm)[1][:, None]/(C*q)
    _, solusi_sinar = integrasi_keluarga_sinar(
        o["delta"], n["jumlah_sinar"], n["rtol_ode"], n["langkah_maks_ode"])
    radius = o["radius_core_um"]*1e-6
    panjang_s = o["panjang_km"]*1000/radius
    tau = []
    for solusi in solusi_sinar:
        setengah_periode = solusi.t_events[0][0]
        jumlah_siklus = np.floor(panjang_s/setengah_periode)
        sisa = panjang_s-jumlah_siklus*setengah_periode
        waktu_siklus = solusi.y_events[0][0, 2]
        tau.append(jumlah_siklus*waktu_siklus+solusi.sol(sisa)[2])
    ng = indeks_silica(lambda_nm)[1]
    return radius*ng[:, None]*np.asarray(tau)[None, :]/C


def respons_fisik(sumber, o, n):
    lam, bobot_lambda = grid_spektrum(sumber, o, n["jumlah_lambda"])
    eta = efisiensi_kopling(lam, o)
    bobot_terima = bobot_lambda*eta
    efisiensi = bobot_terima.sum()
    redaman = 10**(-(o["rugi_tetap_db"]+o["atenuasi_db_km"]*o["panjang_km"])/10)
    if efisiensi == 0:
        return {"sumber": sumber, "gain": 0.0, "delay_s": np.array([]),
                "bobot": np.array([]), "rata_s": np.nan, "sigma_s": np.nan}
    delay = waktu_sinar(lam, o, n).ravel()
    bobot = np.repeat(bobot_terima/n["jumlah_sinar"], n["jumlah_sinar"])
    bobot /= efisiensi
    rata = np.sum(bobot*delay)
    sigma = np.sqrt(np.sum(bobot*(delay-rata)**2))
    return {"sumber": sumber, "gain": efisiensi*redaman, "delay_s": delay,
            "bobot": bobot, "rata_s": rata, "sigma_s": sigma}


def bentuk_fir(respons, dt):
    if respons["gain"] == 0:
        return np.zeros(1), 0.0
    asal = np.floor(respons["delay_s"].min()/dt)*dt
    posisi = (respons["delay_s"]-asal)/dt
    kiri = np.floor(posisi).astype(int)
    fraksi = posisi-kiri
    ukuran = int(kiri.max())+2
    if ukuran > 2_000_000:
        raise ValueError("Lebar FIR melebihi dua juta sampel.")
    h = np.zeros(ukuran)
    daya = respons["gain"]*respons["bobot"]
    np.add.at(h, kiri, daya*(1-fraksi))
    np.add.at(h, kiri+1, daya*fraksi)
    return h, float(asal)


def kirim_frame(respons, bit, o, n, t):
    tb = 1/(t["bitrate_mbps"]*1e6)
    dt = tb/n["sampel_per_bit"]
    daya_tx = 1e-3*10**(o["daya_tx_dbm"]/10)
    x = np.repeat(bit, n["sampel_per_bit"])*daya_tx
    h, asal = bentuk_fir(respons, dt)
    y = fftconvolve(x, h, mode="full")
    daya_rx = o["daya_tx_dbm"]+10*np.log10(respons["gain"]) if respons["gain"] > 0 else -np.inf
    link_ok = bool(daya_rx >= o["sensitivitas_dbm"])
    if respons["gain"] == 0:
        sampel_s = np.full(len(bit), np.nan)
        sampel_w = np.full(len(bit), np.nan)
        bit_rx = np.full(len(bit), -1, dtype=int)
        ambang = np.nan
        salah = None
    else:
        sampel_s = respons["rata_s"]+(np.arange(len(bit))+0.5)*tb
        sampel_w = np.interp((sampel_s-asal)/dt, np.arange(len(y)), y)
        ambang = 0.5*daya_tx*respons["gain"]
        bit_rx = (sampel_w >= ambang).astype(int)
        salah = int(np.count_nonzero(bit_rx != bit))
    return {"dt": dt, "tb": tb, "asal_s": asal, "x": x, "h": h, "y": y,
            "bit_tx": bit, "bit_rx": bit_rx, "sampel_s": sampel_s,
            "sampel_w": sampel_w, "ambang_w": ambang, "salah_bit": salah,
            "daya_rx_dbm": float(daya_rx), "link_ok": link_ok}


def baca_misi(frame, respons):
    hasil = []
    for nomor, kode_tx in enumerate(URUTAN_MISI):
        awal = PANJANG_PREAMBULE + nomor*BIT_PER_PAKET
        akhir = awal + BIT_PER_PAKET
        bit_rx = frame["bit_rx"][awal:akhir]
        ada_data = bool(np.all(bit_rx >= 0))
        paket = baca_paket(bit_rx.tolist()) if ada_data else {"nomor": -1, "kode": -1, "crc_ok": False}
        diterima = bool(frame["link_ok"] and paket["crc_ok"] and paket["nomor"] == nomor)
        waktu = respons["rata_s"] + akhir*frame["tb"] if ada_data else None
        hasil.append({"nomor_tx": nomor, "kode_tx": kode_tx,
                      "nomor_rx": paket["nomor"], "kode_rx": paket["kode"],
                      "crc_ok": paket["crc_ok"], "diterima": diterima,
                      "tiba_fisis_s": waktu,
                      "bit_tx": "".join(str(int(x)) for x in frame["bit_tx"][awal:akhir]),
                      "bit_rx": "".join(str(int(x)) for x in bit_rx) if ada_data else "",
                      "salah_bit": int(np.count_nonzero(bit_rx != frame["bit_tx"][awal:akhir])) if ada_data else None})
    return hasil


def simulasi(sumber, o=None, n=None, t=None):
    o, n, t = dict(o or OPTIK), dict(n or NUMERIK), dict(t or TRANSMISI)
    periksa_parameter(o, n, t)
    bit = np.array(bit_misi(t["jumlah_bit"], t["seed"]), dtype=int)
    respons = respons_fisik(sumber, o, n)
    frame = kirim_frame(respons, bit, o, n, t)
    paket = baca_misi(frame, respons)
    if respons["gain"] == 0:
        status = "Tidak terkopel"
    elif not frame["link_ok"]:
        status = "Daya kurang"
    else:
        status = "Semua paket diterima" if all(p["diterima"] for p in paket) else "Ada paket ditolak"
    ringkasan = {
        "Sumber": sumber, "Profil": o["profil"], "Panjang (km)": o["panjang_km"],
        "P TX (dBm)": o["daya_tx_dbm"], "P RX bit 1 (dBm)": frame["daya_rx_dbm"],
        "Atenuasi (dB/km)": o["atenuasi_db_km"], "Bitrate (Mbit/s)": t["bitrate_mbps"],
        "Waktu rambat (us)": respons["rata_s"]*1e6, "Delta T RMS (ns)": respons["sigma_s"]*1e9,
        "Salah bit": frame["salah_bit"], "Jumlah bit": len(bit),
        "Paket diterima": sum(p["diterima"] for p in paket),
        "Perintah benar": sum(p["diterima"] and p["kode_rx"] == p["kode_tx"] for p in paket),
        "Jumlah paket": len(paket), "Status": status,
    }
    return {"optik": o, "numerik": n, "transmisi": t, "respons": respons,
            "frame": frame, "paket": paket, "ringkasan": ringkasan}


def matriks_sumber(o, n, t):
    baris = []
    for sumber in ("Laser", "Putih"):
        hasil = simulasi(sumber, o, n, t)["ringkasan"]
        hasil["Spektrum (nm)"] = f'{o["laser_pusat_nm"]:g} (sigma {o["laser_sigma_nm"]:g})' if sumber == "Laser" else f'{o["putih_min_nm"]:g}-{o["putih_maks_nm"]:g}'
        baris.append(hasil)
    kolom = ["Sumber", "Spektrum (nm)", "P TX (dBm)", "P RX bit 1 (dBm)",
             "Delta T RMS (ns)", "Waktu rambat (us)", "Salah bit", "Paket diterima", "Perintah benar", "Status"]
    return pd.DataFrame(baris)[kolom]


def matriks_jarak(o, n, t):
    baris = []
    for sumber in ("Laser", "Putih"):
        for label, panjang in [("Dekat", 0.05), ("Menengah", 0.20), ("Jauh", 1.00)]:
            hasil = simulasi(sumber, {**o, "panjang_km": panjang}, n, t)["ringkasan"]
            hasil["Jarak"] = label
            baris.append(hasil)
    kolom = ["Sumber", "Jarak", "Panjang (km)", "P TX (dBm)", "P RX bit 1 (dBm)",
             "Waktu rambat (us)", "Delta T RMS (ns)", "Salah bit", "Paket diterima", "Perintah benar", "Status"]
    return pd.DataFrame(baris)[kolom]


def matriks_parameter(o, n, t):
    baris = []
    pengaturan = [("Daya TX", "daya_tx_dbm", 3.0, "dBm"),
                  ("Atenuasi", "atenuasi_db_km", 6.0, "dB/km"),
                  ("Bit rate", "bitrate_mbps", 10.0, "Mbit/s"),
                  ("Panjang gelombang", "laser_pusat_nm", 650.0, "nm"),
                  ("Sudut masuk", "sudut_udara_deg", 15.0, "derajat")]
    for label, key, nilai, unit in pengaturan:
        for sumber in ("Laser", "Putih"):
            if sumber == "Putih" and key == "laser_pusat_nm":
                continue
            for keadaan in ("Awal", "Variasi"):
                ou, tu = dict(o), dict(t)
                target = tu if key in tu else ou
                awal = target[key]
                if keadaan == "Variasi":
                    target[key] = nilai
                hasil = simulasi(sumber, ou, n, tu)["ringkasan"]
                hasil = {"Parameter": label, "Keadaan": keadaan, "Nilai": target[key], "Satuan": unit, **hasil}
                baris.append(hasil)
    return pd.DataFrame(baris)


def sapuan(o, n, t, key, nilai):
    baris = []
    for sumber in ("Laser", "Putih"):
        for angka in nilai:
            ou, tu = dict(o), dict(t)
            (tu if key in tu else ou)[key] = float(angka)
            baris.append(simulasi(sumber, ou, n, tu)["ringkasan"])
    return pd.DataFrame(baris)


def acuan_profil(o, n, t):
    baris = []
    lam = np.array([o["laser_pusat_nm"]])
    for profil in ("step", "graded"):
        ou = {**o, "profil": profil}
        delay = waktu_sinar(lam, ou, n)[0]
        baris.append({"Profil": profil, "Lambda (nm)": float(lam[0]),
                      "Waktu rata-rata (us)": float(delay.mean()*1e6),
                      "Delta T modal RMS (ns)": float(delay.std()*1e9),
                      "Selisih tiba (ns)": float(np.ptp(delay)*1e9)})
    return pd.DataFrame(baris)


def kasus_webots(o, n, t):
    return {
        "laser": simulasi("Laser", o, n, t),
        "putih": simulasi("Putih", o, n, t),
        "putih_lambat": simulasi("Putih", o, n, {**t, "bitrate_mbps": 10.0}),
    }


def ekspor_misi(path, kasus):
    isi = {"mulai_s": 6.0, "interval_perintah_s": 4.0, "durasi_s": 36.0,
           "langkah_target_m": 1.2, "tinggi_m": 1.5, "kasus": {}}
    for key, hasil in kasus.items():
        isi["kasus"][key] = {"ringkasan": hasil["ringkasan"], "paket": hasil["paket"],
                            "link_ok": hasil["frame"]["link_ok"]}
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(isi, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    return path


def uji_numerik(o, n, t):
    baris = []
    lam = np.array([400.0, 550.0, 700.0])
    u2 = (np.arange(n["jumlah_sinar"])+0.5)/n["jumlah_sinar"]
    q = np.sqrt(1-2*o["delta"]*u2)
    a = o["radius_core_um"]*1e-6
    k = np.sqrt(2*o["delta"])/(a*q)
    panjang = o["panjang_km"]*1000
    acuan = panjang*indeks_silica(lam)[1][:, None]/C*(1-o["delta"]*u2+o["delta"]*u2*np.sinc(2*k*panjang/np.pi))/q
    hitung = waktu_sinar(lam, {**o, "profil": "graded"}, n)
    galat = float(np.max(np.abs((hitung-acuan)/acuan)))
    baris.append({"Uji": "Waktu sinar terhadap solusi eksak", "Galat relatif": galat, "Batas": 1e-8})
    for sumber in ("Laser", "Putih"):
        hasil = simulasi(sumber, o, n, t)
        r, f = hasil["respons"], hasil["frame"]
        galat_gain = abs(f["h"].sum()-r["gain"])/r["gain"]
        baris.append({"Uji": f"Konservasi gain {sumber}", "Galat relatif": float(galat_gain), "Batas": 1e-10})
        waktu_fir = f["asal_s"] + np.arange(len(f["h"]))*f["dt"]
        mean_fir = float(np.sum(waktu_fir*f["h"])/f["h"].sum())
        baris.append({"Uji": f"Momen pertama FIR {sumber}", "Galat relatif": abs(mean_fir/r["rata_s"]-1), "Batas": 1e-10})
        halus = {**n, "jumlah_lambda": n["jumlah_lambda"]*2, "jumlah_sinar": n["jumlah_sinar"]*2,
                 "sampel_per_bit": n["sampel_per_bit"]*2}
        pembanding = simulasi(sumber, o, halus, t)
        galat_sigma = abs(r["sigma_s"]/pembanding["respons"]["sigma_s"]-1)
        baris.append({"Uji": f"Konvergensi RMS {sumber}", "Galat relatif": float(galat_sigma), "Batas": 1e-3})
        beda_bit = np.count_nonzero(f["bit_rx"] != pembanding["frame"]["bit_rx"])
        baris.append({"Uji": f"Konvergensi keputusan bit {sumber}", "Galat relatif": float(beda_bit), "Batas": 0.0})
    x, h = np.array([1., 0., 1., 1., 0.]), np.array([0.2, 0.5, 0.3])
    galat_konvolusi = float(np.max(np.abs(fftconvolve(x, h)-np.convolve(x, h))))
    baris.append({"Uji": "FFT terhadap konvolusi langsung", "Galat relatif": galat_konvolusi, "Batas": 1e-12})
    hasil = pd.DataFrame(baris)
    hasil["Lulus"] = hasil["Galat relatif"] <= hasil["Batas"]
    if not hasil["Lulus"].all():
        raise AssertionError(hasil.to_string(index=False))
    return hasil
