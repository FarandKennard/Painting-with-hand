import math
import time
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

options = vision.HandLandmarkerOptions(
    base_options=python.BaseOptions(model_asset_path="hand_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
)

MERAH, PUTIH, ABU = (0, 0, 255), (255, 255, 255), (60, 60, 60)
MODE = {"LUKIS": MERAH, "HAPUS": (255, 160, 0), "JEDA": (0, 180, 255)}  # warna BGR
KUAS, PENGHAPUS = 8, 60
HALUS = 0.5  # kecil = makin mulus, besar = makin responsif
jari = [[0,1,2,3,4], [0,5,6,7,8], [0,9,10,11,12], [0,13,14,15,16], [0,17,18,19,20]]

def lurus(p, mcp):
    # jari lurus kalau jarak pangkal-ujung hampir sama dengan panjang ruasnya
    xyz = [(p[i].x, p[i].y, p[i].z) for i in range(mcp, mcp + 4)]
    panjang = sum(math.dist(a, b) for a, b in zip(xyz, xyz[1:]))
    return math.dist(xyz[0], xyz[3]) / panjang > 0.85

def menu(frame, aktif):
    h, w = frame.shape[:2]
    cx = w // 2

    # pil transparan
    latar = frame.copy()
    cv2.line(latar, (cx - 55, 40), (cx + 55, 40), (25, 25, 25), 46, cv2.LINE_AA)
    cv2.addWeighted(latar, 0.7, frame, 0.3, 0, frame)

    # titik warna + nama mode
    cv2.circle(frame, (cx - 48, 40), 8, MODE[aktif], -1, cv2.LINE_AA)
    cv2.putText(frame, aktif.title(), (cx - 26, 48),
                cv2.FONT_HERSHEY_DUPLEX, 0.8, PUTIH, 1, cv2.LINE_AA)

    # petunjuk kecil di bawah
    cv2.putText(frame, "C  bersihkan    Q  keluar", (20, h - 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, PUTIH, 1, cv2.LINE_AA)

cap = cv2.VideoCapture(1)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

kanvas = None
posisi = None      # posisi kursor yang sudah dihaluskan
sebelum = None     # titik lukisan terakhir
mode, calon, hitung = "JEDA", "JEDA", 0
terakhir = 0       # kapan tangan terakhir kelihatan

with vision.HandLandmarker.create_from_options(options) as detector:
    while cap.isOpened():
        ok, frame = cap.read()
        if not ok:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        hasil = detector.detect_for_video(image, int(time.monotonic() * 1000))

        h, w = frame.shape[:2]
        if kanvas is None:
            kanvas = frame.copy() * 0

        t = None
        if hasil.hand_landmarks:
            terakhir = time.monotonic()
            t = [(int(p.x * w), int(p.y * h)) for p in hasil.hand_landmarks[0]]
            naik = [lurus(hasil.hand_world_landmarks[0], i) for i in (5, 9, 13, 17)]

            if naik == [True, False, False, False]:
                baru = "LUKIS"
            elif all(naik):
                baru = "HAPUS"
            else:
                baru = "JEDA"

            hitung = hitung + 1 if baru == calon else 1
            calon = baru
            if hitung >= 3 and baru != mode:  # ganti mode kalau sudah stabil
                mode, posisi, sebelum = baru, None, None

            target = t[9] if mode == "HAPUS" else t[8]
            if posisi is None:
                posisi = target
            posisi = tuple(posisi[i] + HALUS * (target[i] - posisi[i]) for i in (0, 1))
            titik = (int(posisi[0]), int(posisi[1]))

            if baru == mode == "LUKIS":
                if sebelum:
                    cv2.line(kanvas, sebelum, titik, MERAH, KUAS, cv2.LINE_AA)
                sebelum = titik
            elif baru == mode == "HAPUS":
                cv2.circle(kanvas, titik, PENGHAPUS, (0, 0, 0), -1)

        elif time.monotonic() - terakhir > 0.3:  # tangan hilang
            mode, posisi, sebelum = "JEDA", None, None

        cat = kanvas.any(axis=2)
        frame[cat] = kanvas[cat]

        if t:
            for urutan in jari:
                for a, b in zip(urutan, urutan[1:]):
                    cv2.line(frame, t[a], t[b], PUTIH, 1, cv2.LINE_AA)
            radius = {"LUKIS": 12, "HAPUS": PENGHAPUS, "JEDA": 18}[mode]
            cv2.circle(frame, titik, radius, MODE[mode], 3, cv2.LINE_AA)
            cv2.circle(frame, titik, 3, PUTIH, -1, cv2.LINE_AA)

        menu(frame, mode)
        cv2.imshow("Virtual Painter", frame)

        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), ord("Q"), 27):
            break
        if key in (ord("c"), ord("C")):
            kanvas[:] = 0

cap.release()
cv2.destroyAllWindows()
cv2.waitKey(1)