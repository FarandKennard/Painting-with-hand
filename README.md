# Painting-with-hand
This is a first ver of painting with hand using pytho. Perhaps I could upgrade it next time  🙌🏻

Ngelukis di udara pakai webcam, cuma modal gerakan tangan. Dibuat dengan Python, OpenCV, dan MediaPipe.

## Gesture

| Gesture | Mode | Fungsi |
|---|---|---|
| Telunjuk doang | LUKIS | Gambar garis merah |
| Telapak dibuka (telunjuk sampai kelingking) | HAPUS | Hapus bagian lukisan |
| Pose lain (misalnya ngepal) | JEDA | Pindahin tangan tanpa gambar |

Tombol: `C` buat bersihin kanvas, `Q` atau `Esc` buat keluar.

## Cara jalanin

Butuh Python 3.12 dan webcam.

```bash
git clone https://github.com/FarandKennard/virtual-painter.git
cd virtual-painter
pip install mediapipe
curl -O https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
python painter.py
```

## Pengaturan

Bisa diubah di bagian atas `painter.py`:

- `KUAS`: tebal garis
- `PENGHAPUS`: ukuran penghapus
- `HALUS`: kehalusan kursor (kecil = mulus, besar = responsif)

## Tips

Pakai cahaya dari depan, latar yang nggak rame, dan jarak tangan sekitar 40–80 cm.
