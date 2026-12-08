import csv
import json
import math
import os
from pathlib import Path
import sys

from controller import Supervisor

# webots/controllers/drone_optik/drone_optik.py -> folder utama repositori.
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"src"))
from protokol import PERINTAH, baca_paket

MASSA = 1.0
GRAVITASI = 9.81
LENGAN = 0.20
K_THRUST = 1e-5
RASIO_TORSI = 0.02
KASUS = ["laser", "putih", "putih_lambat"]
WARNA = [0x174EA6, 0xA22B26, 0x875100]


def batas(x, rendah, tinggi):
    return min(tinggi, max(rendah, x))


def kendali_motor(posisi, kecepatan, rpy, gyro, target):
    roll, pitch, yaw = rpy
    ax = batas(1.4*(target[0]-posisi[0])-2.2*kecepatan[0], -1.8, 1.8)
    ay = batas(1.4*(target[1]-posisi[1])-2.2*kecepatan[1], -1.8, 1.8)
    az = batas(6.0*(target[2]-posisi[2])-4.0*kecepatan[2], -4.0, 5.0)
    ax_body = math.cos(yaw)*ax + math.sin(yaw)*ay
    ay_body = -math.sin(yaw)*ax + math.cos(yaw)*ay
    roll_target = batas(-ay_body/GRAVITASI, -0.22, 0.22)
    pitch_target = batas(ax_body/GRAVITASI, -0.22, 0.22)
    yaw_error = math.atan2(math.sin(-yaw), math.cos(-yaw))
    tx = batas(0.8*(roll_target-roll)-0.20*gyro[0], -0.35, 0.35)
    ty = batas(0.8*(pitch_target-pitch)-0.20*gyro[1], -0.35, 0.35)
    tz = batas(0.35*yaw_error-0.16*gyro[2], -0.15, 0.15)
    thrust = MASSA*(GRAVITASI+az)/max(0.7, math.cos(roll)*math.cos(pitch))
    dx, dy, dz = tx/(4*LENGAN), ty/(4*LENGAN), tz/(4*RASIO_TORSI)
    gaya = [thrust/4+dx-dy+dz, thrust/4-dx-dy-dz,
            thrust/4+dx+dy-dz, thrust/4-dx+dy+dz]
    return [math.sqrt(batas(f, 0, K_THRUST*900**2)/K_THRUST) for f in gaya]


def terima_perintah(paket, nomor, link_ok):
    bit = paket["bit_rx"]
    if len(bit) != 24:
        return None
    data = baca_paket([int(x) for x in bit])
    if not link_ok or not data["crc_ok"] or data["nomor"] != nomor:
        return None
    return data["kode"]


def ubah_target(target, kode, langkah):
    arah = {0: (0, 0), 1: (1, 0), 2: (0, 1), 3: (-1, 0), 4: (0, -1)}
    dx, dy = arah[kode]
    return [target[0]+dx*langkah, target[1]+dy*langkah, target[2]]


def gambar_jejak(coord, indeks, posisi):
    count = coord.getCount()
    coord.insertMFVec3f(-1, [posisi[0], posisi[1], 0.025])
    indeks.insertMFInt32(indeks.getCount()-1, count)


def jalankan():
    robot = Supervisor()
    key = robot.getCustomData()
    nomor_kasus = KASUS.index(key)
    misi = json.loads((ROOT/"hasil/misi_webots.json").read_text(encoding="utf-8"))
    kasus = misi["kasus"][key]
    ringkasan = kasus["ringkasan"]
    step = int(robot.getBasicTimeStep())
    imu, gps, gyro = [robot.getDevice(name) for name in ("imu", "gps", "gyro")]
    for sensor in (imu, gps, gyro):
        sensor.enable(step)
    motor = [robot.getDevice(name) for name in ("fl", "fr", "rl", "rr")]
    for item in motor:
        item.setPosition(float("inf"))
        item.setVelocity(0)
    basis_x = [-4.0, 0.0, 4.0][nomor_kasus]
    target = [basis_x, 0.0, misi["tinggi_m"]]
    trail = robot.getFromDef("JEJAK_"+key.upper())
    geometry = trail.getField("geometry").getSFNode()
    coord = geometry.getField("coord").getSFNode().getField("point")
    indeks = geometry.getField("coordIndex")
    nomor = 0
    status = "Lepas landas"
    direktori = ROOT/"hasil/webots"
    direktori.mkdir(parents=True, exist_ok=True)
    path = direktori/(key+"_gerak.csv")
    paket_path = direktori/(key+"_perintah.csv")
    selesai = False
    captured = False
    terakhir = -1.0
    last_packet = 0
    with path.open("w", newline="", encoding="utf-8") as file, paket_path.open("w", newline="", encoding="utf-8") as pfile:
        log = csv.writer(file)
        plog = csv.writer(pfile)
        log.writerow(["t_s", "x_m", "y_m", "z_m", "target_x_m", "target_y_m", "target_z_m", "roll_rad", "pitch_rad", "yaw_rad"])
        plog.writerow(["t_eksekusi_s", "nomor", "kode_rx", "diterima", "tiba_fisis_s"])
        while robot.step(step) != -1:
            waktu = robot.getTime()
            posisi, velocity = gps.getValues(), gps.getSpeedVector()
            rpy, laju = imu.getRollPitchYaw(), gyro.getValues()
            if not all(math.isfinite(x) for x in posisi+rpy+laju):
                continue
            if nomor < len(kasus["paket"]) and waktu >= misi["mulai_s"]+nomor*misi["interval_perintah_s"]:
                paket = kasus["paket"][nomor]
                kode = terima_perintah(paket, nomor, kasus["link_ok"])
                if kode is None:
                    status = f"Paket {nomor+1} ditolak. Tahan target"
                else:
                    target = ubah_target(target, kode, misi["langkah_target_m"])
                    status = f"Paket {nomor+1} diterima. {PERINTAH[kode]}"
                last_packet += int(kode is not None)
                plog.writerow([waktu, nomor, kode, kode is not None, paket["tiba_fisis_s"]])
                pfile.flush()
                nomor += 1
            target_kendali = [target[0], target[1], min(target[2], 0.16+0.55*waktu)]
            for item, omega in zip(motor, kendali_motor(posisi, velocity, rpy, laju, target_kendali)):
                item.setVelocity(omega)
            if waktu-terakhir >= 0.1:
                log.writerow([waktu, *posisi, *target_kendali, *rpy])
                file.flush()
                gambar_jejak(coord, indeks, posisi)
                x = 0.025 + nomor_kasus*0.325
                judul = ["LASER", "CAHAYA PUTIH", "PUTIH BITRATE RENDAH"][nomor_kasus]
                robot.setLabel(nomor_kasus*10, f'{judul}  {ringkasan["Bitrate (Mbit/s)"]:g} Mbit/s', x, 0.025, 0.055, WARNA[nomor_kasus])
                robot.setLabel(nomor_kasus*10+1, f'P RX {ringkasan["P RX bit 1 (dBm)"]:.2f} dBm\nRMS {ringkasan["Delta T RMS (ns)"]:.3f} ns\n{ringkasan["Salah bit"]}/{ringkasan["Jumlah bit"]} bit salah', x, 0.077, 0.045, 0x171717)
                robot.setLabel(nomor_kasus*10+2, status, x, 0.207, 0.040, WARNA[nomor_kasus])
                if nomor_kasus == 0:
                    robot.setLabel(99, f'Kelompok 3    Graded-index {ringkasan["Panjang (km)"]*1000:g} m    Waktu {waktu:.1f} s    Tombol Pause untuk jeda', 0.025, 0.93, 0.043, 0x171717)
                terakhir = waktu
            if not selesai and waktu >= misi["durasi_s"]:
                file.flush()
                pfile.flush()
                (direktori/(key+"_selesai.json")).write_text(json.dumps({"paket_diterima": last_packet, "posisi_akhir_m": posisi, "target_akhir_m": target}), encoding="utf-8")
                print(key, "selesai", "paket", last_packet, "posisi", [round(x, 3) for x in posisi], flush=True)
                selesai = True
            if nomor_kasus == 0 and not captured and waktu >= misi["durasi_s"]+0.5:
                robot.exportImage(str(direktori/"demonstrasi_webots.png"), 95)
                captured = True
                if os.environ.get("OPTIK_AUTOQUIT") == "1":
                    robot.simulationQuit(0)
                    return
                else:
                    robot.simulationSetMode(Supervisor.SIMULATION_MODE_PAUSE)


if __name__ == "__main__":
    jalankan()
