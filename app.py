import streamlit as st

st.set_page_config(
    page_title="محلل إشارات MACD + RSI + CCI",
    page_icon="📊",
    layout="centered",
)

st.markdown(
    "<h1 style='text-align: center;'>🎯 محلل إشارات المؤشرات الثلاثة</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='text-align: center;'>الشمعة: <b>M10 (10 دقائق)</b> | مدة الصفقة: <b>00:02:30</b></p>",
    unsafe_allow_html=True,
)

if "history" not in st.session_state:
    st.session_state.history = []

PO_PAIRS = [
    # أزواج رئيسية وتقاطعية (OTC + عادي)
    "EUR/USD OTC", "GBP/USD OTC", "USD/JPY OTC", "USD/CHF OTC", "AUD/USD OTC",
    "USD/CAD OTC", "NZD/USD OTC", "EUR/GBP OTC", "EUR/JPY OTC", "GBP/JPY OTC",
    "EUR/CHF OTC", "EUR/AUD OTC", "EUR/CAD OTC", "EUR/NZD OTC", "GBP/CHF OTC",
    "GBP/AUD OTC", "GBP/CAD OTC", "GBP/NZD OTC", "AUD/JPY OTC", "AUD/CAD OTC",
    "AUD/CHF OTC", "AUD/NZD OTC", "CAD/JPY OTC", "CAD/CHF OTC", "CHF/JPY OTC",
    "NZD/JPY OTC", "NZD/CAD OTC", "NZD/CHF OTC",
    # أزواج إقليمية وناشئة شائعة في OTC
    "USD/BRL OTC", "USD/ARS OTC", "USD/CLP OTC", "USD/COP OTC", "USD/MXN OTC",
    "USD/MYR OTC", "USD/PHP OTC", "USD/SGD OTC", "USD/THB OTC", "USD/IDR OTC",
    "USD/INR OTC", "USD/PKR OTC", "USD/BDT OTC", "USD/NGN OTC", "USD/ZAR OTC",
    "USD/TRY OTC", "USD/EGP OTC", "USD/CNH OTC", "USD/SAR OTC", "USD/AED OTC",
    "USD/QAR OTC", "USD/KWD OTC", "USD/JOD OTC", "EUR/TRY OTC",
    # أزواج فورية (بدون OTC)
    "EUR/USD", "GBP/USD", "USD/JPY", "USD/CHF", "AUD/USD", "USD/CAD",
    "NZD/USD", "EUR/GBP", "EUR/JPY", "GBP/JPY", "AUD/CAD", "AUD/CHF",
    "CHF/JPY", "USD/BRL", "USD/ARS", "USD/CLP", "USD/MXN", "USD/CNH",
    # خيار مخصص
    "زوج مخصص (اكتب يدوياً)",
]

col_pair, col_mode = st.columns(2)
with col_pair:
    selected_pair = st.selectbox("اختر الزوج من قائمة بوكت أوبشن", PO_PAIRS, index=0)
    if selected_pair == "زوج مخصص (اكتب يدوياً)":
        pair = st.text_input("اكتب اسم الزوج", value="USD/RUB OTC").strip() or "CUSTOM OTC"
    else:
        pair = selected_pair

with col_mode:
    mode = st.selectbox(
        "شرط الدخول",
        [
            "توافق كامل (3 من 3 مؤشرات)",
            "أغلبية (2 من 3 بدون تعارض)",
        ],
    )

st.markdown("### 1) مؤشر MACD (12, 26, 9)")
c1, c2 = st.columns(2)
with c1:
    macd_dir = st.selectbox("اتجاه الخطوط / الأسهم", ["هبوط ⬇️", "صعود ⬆️", "عرضي ↔️"], key="macd_dir")
with c2:
    macd_zero = st.selectbox("الموقع بالنسبة لخط الصفر", ["تحت خط الصفر (-)", "فوق خط الصفر (+)"], key="macd_zero")

st.markdown("### 2) مؤشر RSI (14)")
c3, c4 = st.columns(2)
with c3:
    rsi_dir = st.selectbox("اتجاه السهم", ["هبوط ⬇️", "صعود ⬆️", "عرضي ↔️"], key="rsi_dir")
with c4:
    rsi_zone = st.selectbox(
        "المنطقة (70 / 50 / 30)",
        ["قرب 50", "قرب/فوق 70 (تشبع شرائي)", "قرب/تحت 30 (تشبع بيعي)"],
        key="rsi_zone",
    )

st.markdown("### 3) مؤشر CCI (20)")
c5, c6 = st.columns(2)
with c5:
    cci_dir = st.selectbox("اتجاه السهم", ["هبوط ⬇️", "صعود ⬆️", "عرضي ↔️"], key="cci_dir")
with c6:
    cci_zone = st.selectbox(
        "المنطقة (100 / -100 / -200)",
        ["بين -100 و +100", "فوق +100", "تحت -100"],
        key="cci_zone",
    )

btn_col1, btn_col2 = st.columns([2, 1])
with btn_col1:
    analyze_btn = st.button("توليد إشارة الصفقة (00:02:30)", use_container_width=True, type="primary")
with btn_col2:
    clear_btn = st.button("مسح السجل", use_container_width=True)

if clear_btn:
    st.session_state.history = []
    st.rerun()

if analyze_btn:
    dirs = [macd_dir, rsi_dir, cci_dir]
    up_count = sum(1 for d in dirs if d.startswith("صعود"))
    down_count = sum(1 for d in dirs if d.startswith("هبوط"))

    signal = "WAIT"
    confidence = 50
    reasons = []

    if mode.startswith("توافق كامل"):
        if down_count == 3:
            signal = "PUT"
            confidence = 76
            reasons.append("توافق كامل للأسهم الثلاثة نحو الهبوط.")
        elif up_count == 3:
            signal = "CALL"
            confidence = 76
            reasons.append("توافق كامل للأسهم الثلاثة نحو الصعود.")
        else:
            reasons.append(f"الأسهم غير متوافقة بالكامل (صعود: {up_count} | هبوط: {down_count}).")
    else:
        if down_count >= 2 and up_count == 0:
            signal = "PUT"
            confidence = 66
            reasons.append("أغلبية هابطة واضحة دون تعارض صاعد.")
        elif up_count >= 2 and down_count == 0:
            signal = "CALL"
            confidence = 66
            reasons.append("أغلبية صاعدة واضحة دون تعارض هابط.")
        else:
            reasons.append("تضارب بين المؤشرات؛ الأفضل تجنب الصفقة.")

    if signal == "PUT" and macd_zero.startswith("تحت"):
        confidence += 4
    if signal == "CALL" and macd_zero.startswith("فوق"):
        confidence += 4
    if signal == "PUT" and ("70" in rsi_zone or "+100" in cci_zone):
        confidence += 3
    if signal == "CALL" and ("30" in rsi_zone or "-100" in cci_zone):
        confidence += 3
    confidence = min(confidence, 85)

    st.divider()
    if signal == "PUT":
        st.error(f"📉 إشارة هبوط (بيع / PUT) — توافق تقديري: {confidence}%")
    elif signal == "CALL":
        st.success(f"📈 إشارة صعود (شراء / CALL) — توافق تقديري: {confidence}%")
    else:
        st.warning("⏸️ انتظار (عدم دخول) — التوافق غير كافٍ")

    st.write(f"**الزوج:** {pair} | **الشمعة:** M10 | **مدة الصفقة:** 00:02:30")
    st.write("**التحليل:** " + " ".join(reasons))

    st.session_state.history.insert(
        0,
        {
            "الزوج": pair,
            "الإشارة": signal,
            "التوافق": "-" if signal == "WAIT" else f"{confidence}%",
            "MACD": f"{macd_dir} / {macd_zero}",
            "RSI": rsi_dir,
            "CCI": cci_dir,
        },
    )
    st.session_state.history = st.session_state.history[:10]

if st.session_state.history:
    st.markdown("### سجل آخر 10 إشارات")
    st.dataframe(st.session_state.history, use_container_width=True)

st.caption("تنبيه: هذه الأداة لتنظيم قراءة المؤشرات الثلاثة فقط ولا تضمن نتيجة الصفقة في أسواق OTC.")
