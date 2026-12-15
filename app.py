# =============================================================================
# app.py  (front-end med Streamlit)
# =============================================================================
# ANSVAR
#   Guidat flöde i webbläsaren: polisen tar först en bild genom framrutan och
#   sedan genom bakrutan. Eftersom appen ber om bilderna i tur och ordning vet
#   vi vilken bild som är vilken rad. Ingen egen logik om säten här, samma
#   detect -> ground -> reason som main.py.
#
# KÖR
#   streamlit run app.py                            (bara på den här datorn)
#   streamlit run app.py --server.address 0.0.0.0   (nås från HoloLens/mobil
#                                                    via http://<datorns-ip>:8501)
#
# OBS
#   Webbläsare släpper bara fram kameran på https eller localhost. Från
#   HoloLens kan det behövas https (t.ex. ngrok eller ett eget certifikat).
#   Läget "Ladda upp bilder" fungerar utan kamera och är bra för test.
# =============================================================================

import base64
import html
import tempfile
from pathlib import Path

import cv2
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

from src.detect import VIDEO_SUFFIXES, detect
from src.ground import CONF_POSSIBLE, MIRROR, ground
from src.reason import reason

STEPS = [
    ("front", "1. Framrutan", "Ställ dig framför bilen och ta en bild genom framrutan"),
    ("rear", "2. Bakrutan", "Gå runt bilen och ta en bild genom bakrutan"),
]
ROW_TITLES = {"front": "Framsäte", "rear": "Baksäte"}

# Utseende per tillstånd: (bakgrund, kant- och textfärg, text).
STATE_STYLES = {
    "occupied": ("#fde2e2", "#d93025", "Upptaget"),
    "empty": ("#e6f4ea", "#1e8e3e", "Tomt"),
    "uncertain": ("#fef7e0", "#e37400", "Osäkert"),
    "not_observed": ("#f1f3f4", "#80868b", "Ej kontrollerat"),
}

# Visningsnamn på svenska. Saknas ett namn här visas namnet från ontology.lp.
SEAT_LABELS = {
    "driver_seat": "Förare",
    "front_passenger_seat": "Passagerare",
    "rear_left": "Bak vänster",
    "rear_middle": "Bak mitten",
    "rear_right": "Bak höger",
}


def run_detect(upload) -> tuple[dict, Image.Image]:
    # detect() vill ha en filsökväg, så filen sparas tillfälligt på disk.
    # Returnerar även en bild att rita boxarna på (för video: mittersta rutan).
    suffix = Path(upload.name).suffix.lower() or ".jpg"
    with tempfile.NamedTemporaryFile(suffix=suffix) as f:
        f.write(upload.getvalue())
        f.flush()
        result = detect(f.name)
        if suffix in VIDEO_SUFFIXES:
            preview = middle_frame(f.name)
        else:
            preview = Image.open(f.name).convert("RGB")
    return result, preview


def middle_frame(video_path: str) -> Image.Image:
    video = cv2.VideoCapture(video_path)
    video.set(cv2.CAP_PROP_POS_FRAMES, video.get(cv2.CAP_PROP_FRAME_COUNT) // 2)
    ok, frame = video.read()
    video.release()
    if not ok:
        return Image.new("RGB", (640, 360), "lightgray")
    return Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))


def draw_boxes(preview: Image.Image, result: dict, window: str) -> Image.Image:
    # Rita ut de personer som ground() tar med, så att polisen ser vad
    # systemet har grundat sitt svar på.
    picture = preview.copy()
    width, height = picture.size
    draw = ImageDraw.Draw(picture)
    line = max(2, width // 200)
    font = ImageFont.load_default(size=max(14, width // 30))

    for d in result["detections"]:
        conf = round(d["confidence"] * 100)
        if d["class"] != "person" or conf < CONF_POSSIBLE:
            continue
        b = d["box"]
        box = (b["x1"] * width, b["y1"] * height, b["x2"] * width, b["y2"] * height)
        draw.rectangle(box, outline="red", width=line)
        label = f"{window}_{d['id']} {conf}%"
        text_box = draw.textbbox((box[0], box[1]), label, font=font)
        draw.rectangle(text_box, fill="red")
        draw.text((box[0], box[1]), label, fill="white", font=font)
    return picture


def seat_svg(seat: dict, x: float, y: float, w: float, h: float) -> str:
    # Ett säte: rundad ruta i tillståndets färg, nackstöd baktill och text.
    background, color, text = STATE_STYLES[seat["state"]]
    # Streckad kant för "ej kontrollerat", så att den inte förväxlas med tomt.
    dash = ' stroke-dasharray="8 6"' if seat["state"] == "not_observed" else ""
    cx = x + w / 2
    name = html.escape(SEAT_LABELS.get(seat["name"], seat["name"]))
    conf = f"{seat['confidence']} %" if seat["confidence"] is not None else ""

    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" '
        f'fill="{background}" stroke="{color}" stroke-width="3"{dash}/>',
        f'<rect x="{cx - w * 0.3}" y="{y + h - 16}" width="{w * 0.6}" '
        f'height="9" rx="4" fill="{color}" opacity="0.35"/>',
        f'<text x="{cx}" y="{y + 30}" font-size="13" font-weight="600" '
        f'fill="#202124">{name}</text>',
        f'<text x="{cx}" y="{y + 54}" font-size="12" font-weight="700" '
        f'fill="{color}">{text}</text>',
        f'<text x="{cx}" y="{y + 73}" font-size="11" fill="#5f6368">{conf}</text>',
    ]
    if seat["name"] == "driver_seat":
        # Ratt framför förarsätet, så att det syns vilken sida som är fram.
        parts.append(f'<circle cx="{cx}" cy="{y - 20}" r="13" fill="none" '
                     f'stroke="#5f6368" stroke-width="4"/>')
    return "".join(parts)


def car_svg(seats: list) -> str:
    # Bilen sedd uppifrån, fronten uppåt. Position 1 (bilens vänster) hamnar
    # då till vänster i bilden. Antalet säten per rad kommer från ontologin.
    parts = [
        # kaross, vindruta och bakruta
        '<rect x="20" y="20" width="360" height="500" rx="80" '
        'fill="#e8eaed" stroke="#5f6368" stroke-width="4"/>',
        '<polygon points="100,75 300,75 320,115 80,115" fill="#cfe3f7" '
        'stroke="#5f6368" stroke-width="2"/>',
        '<polygon points="75,440 325,440 305,475 95,475" fill="#cfe3f7" '
        'stroke="#5f6368" stroke-width="2"/>',
        '<text x="200" y="55" font-size="13" font-weight="700" '
        'fill="#5f6368">FRAM</text>',
        '<text x="200" y="500" font-size="13" font-weight="700" '
        'fill="#5f6368">BAK</text>',
    ]

    gap, left, width, height = 12, 45, 310, 100
    for i, row in enumerate(ROW_TITLES):
        row_seats = sorted((s for s in seats if s["row"] == row),
                           key=lambda s: s["pos"])
        if not row_seats:
            continue
        y = 150 + i * 150
        w = (width - (len(row_seats) - 1) * gap) / len(row_seats)
        for j, seat in enumerate(row_seats):
            parts.append(seat_svg(seat, left + j * (w + gap), y, w, height))

    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 540" '
            'font-family="Helvetica, Arial, sans-serif" text-anchor="middle">'
            + "".join(parts) + "</svg>")


def show_seats(answer: dict) -> None:
    if not answer["satisfiable"]:
        st.error("Clingo hittade ingen giltig placering, t.ex. två säkra "
                 "personer på samma säte. Ta om bilderna.")
        return

    # SVG:n bäddas in som bild, så att Streamlit inte försöker tolka den.
    svg = base64.b64encode(car_svg(answer["seats"]).encode()).decode()
    st.markdown(f'<img src="data:image/svg+xml;base64,{svg}" '
                'style="width:100%; max-width:420px; display:block; margin:auto;">',
                unsafe_allow_html=True)


# ------------------------------------------------------------------ sidan ----

st.set_page_config(page_title="Säteskontroll")
st.title("Säteskontroll")

upload_mode = st.toggle("Ladda upp bild eller video i stället för att använda "
                        "kameran")

UPLOAD_TYPES = ["jpg", "jpeg", "png"] + [s.lstrip(".") for s in VIDEO_SUFFIXES]

images = {}
for window, title, instruction in STEPS:
    st.subheader(title)
    if upload_mode:
        image = st.file_uploader(instruction + " (bild eller kort video)",
                                 type=UPLOAD_TYPES, key=f"upload_{window}")
    else:
        image = st.camera_input(instruction, key=f"camera_{window}")
    if image is not None:
        images[window] = image

if not images:
    st.info("Ta minst en bild för att kunna analysera. En rad utan bild "
            "visas som ej kontrollerad.")
    st.stop()

if st.button("Analysera", type="primary"):
    facts = ""
    results = {}
    previews = {}
    with st.spinner("Analyserar... (en video kan ta en stund)"):
        for window, image in images.items():
            results[window], previews[window] = run_detect(image)
            facts += ground(results[window], window)
        answer = reason(facts)

    st.divider()
    show_seats(answer)

    with st.expander("Vad såg systemet?"):
        for window in images:
            caption = ROW_TITLES[window]
            frames = results[window]["frames"]
            if frames > 1:
                caption += (f": video, {frames} bildrutor analyserade, boxarna "
                            "är medelvärden ritade på mittersta rutan")
            if MIRROR[window]:
                caption += " (bilden är spegelvänd: längst till höger = förarsidan)"
            st.image(draw_boxes(previews[window], results[window], window),
                     caption=caption)

    with st.expander("Fakta som skickades till Clingo"):
        st.code(facts)
