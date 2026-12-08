PERINTAH = {0: "Tahan", 1: "Maju", 2: "Kiri", 3: "Mundur", 4: "Kanan"}
URUTAN_MISI = [1, 2, 3, 4, 1, 0]
PANJANG_PREAMBULE = 40
BIT_PER_PAKET = 24


def crc8(data):
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ 0x07) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


def byte_ke_bit(data):
    return [int(bit) for byte in data for bit in f"{byte:08b}"]


def buat_paket(nomor, kode):
    data = [nomor, kode]
    return byte_ke_bit(data + [crc8(data)])


def baca_paket(bit):
    if len(bit) != BIT_PER_PAKET or any(value not in (0, 1) for value in bit):
        raise ValueError("Paket harus terdiri dari 24 bit biner.")
    data = [int("".join(str(int(x)) for x in bit[i:i + 8]), 2) for i in range(0, 24, 8)]
    valid = crc8(data[:2]) == data[2] and data[1] in PERINTAH
    return {"nomor": data[0], "kode": data[1], "crc_ok": valid}


def bit_misi(jumlah=256, seed=3):
    import random

    inti = [bit for nomor, kode in enumerate(URUTAN_MISI) for bit in buat_paket(nomor, kode)]
    if jumlah < PANJANG_PREAMBULE + len(inti):
        raise ValueError("Frame terlalu pendek untuk enam paket perintah.")
    rng = random.Random(seed)
    awal = [int(x) for x in "0101101100011010010110110001101001011011"]
    akhir = [rng.randrange(2) for _ in range(jumlah - len(awal) - len(inti))]
    return awal + inti + akhir
