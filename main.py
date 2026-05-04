import cv2
import numpy as np
import mediapipe as mp

# ── MediaPipe setup (Cara Standar & Paling Aman) ────────
mp_hands = mp.solutions.hands
mp_face  = mp.solutions.face_mesh
mp_draw  = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.6,
)

face_mesh = mp_face.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6,
)

# ── Buka kamera ─────────────────────────
cap = cv2.VideoCapture(0) # Ubah ke 0 jika kamera tidak menyala

# ── Buka 4 video kucing (file yang sama, offset berbeda) ──
NUM_CATS = 4
cats = []
for i in range(NUM_CATS):
    vc = cv2.VideoCapture('kucing.mp4')
    vc.set(cv2.CAP_PROP_POS_FRAMES, i * 15)  # offset biar tidak sinkron
    cats.append(vc)

# Posisi 4 kucing (x%, y%) relatif terhadap layar
CAT_POSITIONS = [
    (0.20, 0.55),   # kiri tengah
    (0.60, 0.55),   # kanan tengah
    (0.15, 0.80),   # kiri bawah
    (0.65, 0.80),   # kanan bawah
]
CAT_SIZE = 0.35    # ukuran kucing relatif terhadap lebar layar

FINGERTIPS = [4, 8, 12, 16, 20]
NOSE_TIP   = 1

# ── Cek tangan di hidung ─────────────────
def hand_near_nose(nose_pt, hand_landmarks, w, h, threshold=55):
    nx, ny = nose_pt
    for idx in FINGERTIPS:
        lm = hand_landmarks.landmark[idx]
        fx, fy = int(lm.x * w), int(lm.y * h)
        if np.hypot(fx - nx, fy - ny) < threshold:
            return True
    return False

# ── Overlay 1 kucing di posisi tertentu ──
# ── Overlay 1 kucing di posisi tertentu ──
def overlay_one_cat(cat_frame, bg, cx_ratio, cy_ratio, size_ratio):
    
    # --- TAMBAHAN BARU: Potong tepi video untuk buang garis hitam ---
    ch_orig, cw_orig = cat_frame.shape[:2]
    
    # Angka 0.25 berarti membuang 25% area hitam di atas. 
    # Silakan ubah angka-angka ini (0.0 sampai 1.0) jika hitamnya masih sisa.
    y_atas  = int(ch_orig * 0.25) # Buang 25% atas
    y_bawah = int(ch_orig * 0.75) # Buang 5% bawah
    x_kiri  = int(cw_orig * 0.15) # Buang 15% kiri
    x_kanan = int(cw_orig * 0.85) # Buang 15% kanan
    
    # Terapkan potongan
    cat_frame = cat_frame[y_atas:y_bawah, x_kiri:x_kanan]
    # ----------------------------------------------------------------

    h, w = bg.shape[:2]
    cat_w = int(w * size_ratio)
    ch, cw = cat_frame.shape[:2]
    cat_h  = int(cat_w * ch / cw)
    cat_r  = cv2.resize(cat_frame, (cat_w, cat_h))

    # ... (biarkan sisa kode di bawahnya tetap sama seperti sebelumnya) ...

    # Chroma key hijau
    hsv        = cv2.cvtColor(cat_r, cv2.COLOR_BGR2HSV)
    mask_green = cv2.inRange(hsv, np.array([35, 60, 60]), np.array([85, 255, 255]))
    kernel     = np.ones((5, 5), np.uint8)
    mask_green = cv2.morphologyEx(mask_green, cv2.MORPH_CLOSE, kernel)
    mask_green = cv2.GaussianBlur(mask_green, (5, 5), 0)
    mask_cat   = cv2.bitwise_not(mask_green)

    cx = int(w * cx_ratio)
    cy = int(h * cy_ratio)
    x0 = max(0, cx - cat_w // 2)
    y0 = max(0, cy - cat_h // 2)
    x1 = min(w, x0 + cat_w)
    y1 = min(h, y0 + cat_h)

    src_x1 = x1 - x0
    src_y1 = y1 - y0

    roi      = bg[y0:y1, x0:x1]
    cat_crop = cat_r[0:src_y1, 0:src_x1]
    mk_g     = mask_green[0:src_y1, 0:src_x1]
    mk_c     = mask_cat[0:src_y1, 0:src_x1]

    if roi.shape[:2] != cat_crop.shape[:2]:
        return bg

    bg_part  = cv2.bitwise_and(roi,      roi,      mask=mk_g)
    cat_part = cv2.bitwise_and(cat_crop, cat_crop, mask=mk_c)
    bg[y0:y1, x0:x1] = cv2.add(bg_part, cat_part)
    return bg

print("✅ Kicaw Mania x5 jalan! Tekan Q untuk keluar.")

while True:
    success, img = cap.read()
    if not success:
        break

    img     = cv2.flip(img, 1)
    h, w, _ = img.shape
    rgb     = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # ── Baca semua frame kucing ───────────
    cat_frames = []
    for vc in cats:
        ok, cf = vc.read()
        if not ok:
            vc.set(cv2.CAP_PROP_POS_FRAMES, 0)
            _, cf = vc.read()
        cat_frames.append(cf)

    # ── Deteksi wajah ─────────────────────
    face_result = face_mesh.process(rgb)
    nose_pt     = None
    if face_result.multi_face_landmarks:
        lm      = face_result.multi_face_landmarks[0].landmark[NOSE_TIP]
        nose_pt = (int(lm.x * w), int(lm.y * h))
        cv2.circle(img, nose_pt, 8,  (0, 100, 255), -1)
        cv2.circle(img, nose_pt, 14, (0, 100, 255),  2)

    # ── Deteksi tangan ────────────────────
    hand_result = hands.process(rgb)
    touching    = False

    if hand_result.multi_hand_landmarks:
        for hand_lm in hand_result.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_lm, mp_hands.HAND_CONNECTIONS,
                mp_draw.DrawingSpec(color=(0, 255, 150), thickness=2, circle_radius=4),
                mp_draw.DrawingSpec(color=(255, 165, 0), thickness=2))
            lm8 = hand_lm.landmark[8]
            cv2.circle(img, (int(lm8.x*w), int(lm8.y*h)), 10, (255, 0, 0), cv2.FILLED)
            if nose_pt and hand_near_nose(nose_pt, hand_lm, w, h):
                touching = True

    # ── Overlay 4 kucing ──────────────────
    output = img.copy()
    if touching:
        for i, (cx_r, cy_r) in enumerate(CAT_POSITIONS):
            output = overlay_one_cat(cat_frames[i], output, cx_r, cy_r, CAT_SIZE)
        label, color = "KICAW!! x4", (0, 255, 100)
    else:
        label, color = "Sentuh hidungmu!", (255, 255, 255)

    # ── HUD ──────────────────────────────
    cv2.rectangle(output, (0, 0), (w, 50), (15, 15, 15), -1)
    cv2.putText(output, label, (15, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 2, cv2.LINE_AA)
    cv2.putText(output, "KICAW MANIA", (w - 260, h - 15),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 100, 50), 2, cv2.LINE_AA)

    cv2.imshow("Hand Tracking", output)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
for vc in cats:
    vc.release()
cv2.destroyAllWindows()