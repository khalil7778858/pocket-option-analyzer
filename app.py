import hashlib
from datetime import datetime
import numpy as np
import streamlit as st
from PIL import Image

st.set_page_config(
    page_title="محلل صور محلي (بدون مفتاح)",
    page_icon="📐",
    layout="centered",
)

st.markdown("<h1 style='text-align: center;'>📐 محلل لقطة الشاشة المحلي (بدون API)</h1>", unsafe_allow_html=True)
st.markdown(
    "<p style='text-align: center;'>الشمعة: <b>M10</b> | مدة الصفقة: <b>00:02:30</b> | قياس بكسلات محلي</p>",
    unsafe_allow_html=True,
)

if "history" not in st.session_state:
    st.session_state.history = []
if "last_hash" not in st.session_state:
    st.session_state.last_hash = None

uploaded = st.file_uploader("ارفع لقطة الشاشة (يفضل أن تكون المؤشرات الثلاثة بالأسفل)", type=["png", "jpg", "jpeg", "webp"])

st.markdown("### معايرة نطاق المؤشرات الثلاثة (نسبة من ارتفاع الصورة)")
macd_top, macd_bot = st.slider("نطاق MACD", 0.0, 1.0, (0.55, 0.72), 0.01)
rsi_top, rsi_bot = st.slider("نطاق RSI", 0.0, 1.0, (0.72, 0.85), 0.01)
cci_top, cci_bot = st.slider("نطاق CCI", 0.0, 1.0, (0.85, 0.97), 0.01)

def analyze_band(arr: np.ndarray, top_r: float, bot_r: float) -> dict:
    h, w, _ = arr.shape
    y1 = max(0, min(h - 1, int(h * top_r)))
    y2 = max(y1 + 1, min(h, int(h * bot_r)))
    band = arr[y1:y2, :, :].astype(np.float32)

    r, g, b = band[:, :, 0], band[:, :, 1], band[:, :, 2]
    # عزل البكسلات الملوّنة الواضحة عن الخلفية الداكنة
    sat_mask = (np.max(band, axis=2) - np.min(band, axis=2)) > 35
    if not np.any(sat_mask):
        return {"trend": "unclear", "bias": 0.0, "green_vs_red": 0.0}

    ys, xs = np.where(sat_mask)
    mid_x = w / 2.0
    left_y = ys[xs < mid_x].mean() if np.any(xs < mid_x) else ys.mean()
    right_y = ys[xs >= mid_x].mean() if np.any(xs >= mid_x) else ys.mean()

    # في الصور: ارتفاع y للأسفل يعني هبوطاً بصرياً، وانخفاض y يعني صعوداً بصرياً
    slope = (left_y - right_y) / max(1.0, (y2 - y1))

    green_pixels = np.sum((g > r + 15) & (g > b + 10) & sat_mask)
    red_pixels = np.sum((r > g + 15) & (r > b + 10) & sat_mask)
    total_gr = max(1, green_pixels + red_pixels)
    gvr = (green_pixels - red_pixels) / total_gr

    if abs(slope) < 0.06:
        trend = "flat"
    elif slope > 0:
        trend = "up"
    else:
        trend = "down"

    return {
        "trend": trend,
        "slope": round(float(slope), 3),
        "green_vs_red": round(float(gvr), 3),
    }

if uploaded:
    raw_bytes = uploaded.getvalue()
    img = Image.open(uploaded).convert("RGB")
    arr = np.array(img)

    # رسم خطوط المعايرة لمعرفة هل النطاق يطابق المؤشرات الثلاثة أم لا
    preview = arr.copy()
    h, w, _ = preview.shape
    for y_ratio, color in [
        (macd_top, (0, 255, 255)), (macd_bot, (0, 255, 255)),
        (rsi_top, (255, 255, 0)),  (rsi_bot, (255, 255, 0)),
        (cci_top, (255, 0, 255)),  (cci_bot, (255, 0, 255)),
    ]:
        y = max(0, min(h - 1, int(h * y_ratio)))
        preview[max(0, y - 1):min(h, y + 2), :, :] = color

    st.image(preview, caption="معاينة نطاقات MACD (سماوي) / RSI (أصفر) / CCI (بنفسجي)", use_container_width=True)

    if st.button("فحص الصورة محلياً", type="primary", use_container_width=True):
        state_hash = hashlib.sha256(
            f"{raw_bytes}|{macd_top}|{macd_bot}|{rsi_top}|{rsi_bot}|{cci_top}|{cci_bot}".encode("utf-8")
        ).hexdigest()

        if state_hash == st.session_state.last_hash:
            st.warning("⛔ نفس الصورة ونفس المعايرة تم فحصهما سابقاً؛ ارفع لقطة جديدة بعد تحديث الشارت.")
        else:
            st.session_state.last_hash = state_hash
            m_res = analyze_band(arr, macd_top, macd_bot)
            r_res = analyze_band(arr, rsi_top, rsi_bot)
            c_res = analyze_band(arr, cci_top, cci_bot)

            trends = [m_res["trend"], r_res["trend"], c_res["trend"]]
            if all(t == "down" for t in trends) and m_res["green_vs_red"] <= 0.15:
                signal = "PUT"
                st.error("📉 إشارة هبوط (PUT) — توافق محلي 3/3 | مدة الصفقة: 00:02:30")
            elif all(t == "up" for t in trends) and m_res["green_vs_red"] >= -0.15:
                signal = "CALL"
                st.success("📈 إشارة صعود (CALL) — توافق محلي 3/3 | مدة الصفقة: 00:02:30")
            else:
                signal = "WAIT"
                st.warning("⏸️ انتظار (WAIT) — عدم اكتمال التوافق أو عدم وضوح النطاق")

            st.json({"MACD": m_res, "RSI": r_res, "CCI": c_res})
            st.session_state.history.insert(0, {
                "الوقت": datetime.now().strftime("%H:%M:%S"),
                "الإشارة": signal,
                "MACD": m_res["trend"],
                "RSI": r_res["trend"],
                "CCI": c_res["trend"],
            })
            st.session_state.history = st.session_state.history[:10]

if st.session_state.history:
    st.markdown("### سجل آخر 10 فحوصات")
    st.dataframe(st.session_state.history, use_container_width=True)

st.caption("تنبيه: القياس المحلي يعتمد على محاذاة النطاقات في الصورة ولا يضمن نتيجة الصفقة في أسواق OTC.")
