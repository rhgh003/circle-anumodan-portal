import streamlit as st
import requests
import base64
from datetime import datetime, timedelta, timezone

GSHEET_URL = "https://script.google.com/macros/s/AKfycbzMTG9igKf6BsFwtl-KhDmeDFK80j-nr4vUi0Lf0wx9fGMTejDpglpS22ELGK4Tjaw/exec"

st.set_page_config(page_title="Circle Anumodan Portal - EDC Barabanki", layout="wide")
st.title("🏛️ Circle Anumodan Portal — कार्यालय अधीक्षण अभियन्ता, वि०वि०म० बाराबंकी")

if "form_reset_id" not in st.session_state:
    st.session_state["form_reset_id"] = 0

if "last_submitted_msg" not in st.session_state:
    st.session_state["last_submitted_msg"] = ""

def reset_all_fields():
    st.session_state["form_reset_id"] += 1

fid = st.session_state["form_reset_id"]

letter_options = [
    "पूर्ण जमा योजना",
    "सप्लाई अफोर्डिंग",
    "15% सुपरविजन",
    "पूर्ण जमा एवं 15% सुपरविजन योजना",
    "71.5 रु०/स्क्वायर फीट योजना"
]
khand_options = ["बाराबंकी", "रामनगर", "फतेहपुर", "रामसनेहीघाट", "हैदरगढ़"]
portal_options = ["झटपट", "निवेश मित्र", "आफलाइन"]
unit_options = ["कि0वा0", "के0वी0ए0", "बी0एच0पी0"]

tab1, tab2 = st.tabs(["📝 नई एंट्री भेजें (Division Entry)", "📊 सभी एंट्री देखें (Status / Tracking)"])

with tab1:
    if st.session_state["last_submitted_msg"]:
        st.success(st.session_state["last_submitted_msg"])

    top_c1, top_c2 = st.columns([4, 1])
    with top_c1:
        letter_choice = st.selectbox("योजना चुनें:", letter_options, key=f"letter_{fid}")
    with top_c2:
        st.write("")
        st.write("")
        if st.button("🔄 फॉर्म साफ़ करें", use_container_width=True):
            st.session_state["last_submitted_msg"] = ""
            reset_all_fields()
            st.rerun()

    st.markdown("### 1. खण्ड एवं पत्र का विवरण")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        khand_name = st.selectbox("खण्ड का नाम", khand_options, key=f"khand_{fid}")
    with c2:
        khand_patrank = st.text_input("खण्ड पत्रांक संख्या", key=f"patrank_{fid}", placeholder="जैसे: 1245/वि०वि०ख०...")
    with c3:
        dinank = st.text_input("दिनांक", key=f"dinank_{fid}", placeholder="DD-MM-YYYY")
    with c4:
        portal_name = st.selectbox("पोर्टल", portal_options, key=f"portal_{fid}")

    st.markdown("### 2. संयोजन एवं आवेदक का विवरण")
    col_n1, col_n2 = st.columns(2)
    with col_n1:
        naam = st.text_input("संयोजन / आवेदक का नाम (हिन्दी में) *", key=f"naam_{fid}", placeholder="जैसे: रमेश कुमार")
    with col_n2:
        pata = st.text_input("संयोजन स्थल / पता (हिन्दी में)", key=f"pata_{fid}", placeholder="जैसे: ग्राम-..., बाराबंकी")

    b1, b2, b3, b4 = st.columns([2, 1, 2, 2])
    with b1:
        bhar = st.text_input("स्वीकृत विद्युत भार", key=f"bhar_{fid}", placeholder="जैसे: 25")
    with b2:
        unit_name = st.selectbox("UNIT", unit_options, key=f"unit_{fid}")
    with b3:
        avedan_sankhya = st.text_input("आवेदन संख्या", key=f"avedan_{fid}")
    with b4:
        vidha = st.text_input("विधा", key=f"vidha_{fid}", placeholder="जैसे: एल०एम०वी०-2")

    st.markdown("### 3. टी०सी०, धनराशि एवं संलग्नक (Supporting Document)")
    t1, t2, t3 = st.columns(3)
    with t1:
        tc_patrank = st.text_input("टी०सी० पत्रांक", key=f"tc_no_{fid}")
    with t2:
        tc_dinank = st.text_input("टी०सी० दिनांक", key=f"tc_dt_{fid}", placeholder="DD-MM-YYYY")
    with t3:
        dhanrashi = st.text_input("कुल धनराशि (रु०)", key=f"dhan_{fid}")

    supp_upload = st.file_uploader(
        "📎 संलग्नक PDF अपलोड करें (प्राक्कलन / टी०सी० / आवेदन आदि — केवल PDF)",
        type=["pdf"],
        key=f"supp_pdf_{fid}"
    )
    if supp_upload is not None:
        st.caption(f"📄 चयनित फ़ाइल: **{supp_upload.name}** ({round(supp_upload.size / 1024, 1)} KB)")

    st.markdown("---")
    if st.button("🚀 मण्डल कार्यालय को भेजें (Submit Entry)", type="primary"):
        if not naam.strip():
            st.error("⚠️ कृपया 'संयोजन / आवेदक का नाम' ज़रूर भरें।")
        else:
            p_bar = st.progress(10, text="10% — डेटा तैयार किया जा रहा है...")
            try:
                supp_b64 = ""
                supp_name = ""
                if supp_upload is not None:
                    p_bar.progress(35, text="35% — Supporting PDF पढ़ी जा रही है...")
                    supp_bytes = supp_upload.getvalue()
                    supp_b64 = base64.b64encode(supp_bytes).decode("utf-8")
                    safe_naam = "".join(c for c in naam if c.isalnum() or c in (" ", "_", "-")).strip() or "Doc"
                    supp_name = f"Supp_{safe_naam}_{supp_upload.name}"

                ist = timezone(timedelta(hours=5, minutes=30))
                timestamp = datetime.now(ist).strftime("%d-%m-%Y %H:%M:%S")

                p_bar.progress(65, text="65% — Google Sheet व Drive पर डेटा भेजा जा रहा है...")
                payload = {
                    "action": "create",
                    "timestamp": timestamp,
                    "letter_choice": letter_choice,
                    "khand_name": khand_name,
                    "khand_patrank": khand_patrank.strip(),
                    "dinank": dinank.strip(),
                    "naam": naam.strip(),
                    "pata": pata.strip(),
                    "avedan_sankhya": avedan_sankhya.strip(),
                    "portal": portal_name,
                    "bhar": bhar.strip(),
                    "unit": unit_name,
                    "vidha": vidha.strip(),
                    "yojana": letter_choice,
                    "tc_patrank": tc_patrank.strip(),
                    "tc_dinank": tc_dinank.strip(),
                    "dhanrashi": dhanrashi.strip(),
                    "dispatch_no": "",
                    "dispatch_date": "",
                    "pdf_name": "Pending",
                    "pdf_base64": "",
                    "supp_name": supp_name,
                    "supp_base64": supp_b64,
                    "status": "Not OK"
                }

                res = requests.post(GSHEET_URL, json=payload, timeout=45)
                p_bar.progress(100, text="100% — पूर्ण!")

                if res.status_code == 200 and '"created"' in res.text:
                    resp_json = res.json()
                    sr_no = resp_json.get("sr_no", "")
                    st.session_state["last_submitted_msg"] = (
                        f"✅ एंट्री सफलतापूर्वक सबमिट हो गई है! आपका क्र. सं. (Serial No.): **{sr_no}** है। "
                        f"सभी बॉक्सेस अगली एंट्री के लिए खाली कर दिए गए हैं।"
                    )
                    reset_all_fields()
                    st.rerun()
                else:
                    p_bar.empty()
                    st.error(f"❌ सबमिट विफल रहा। उत्तर: {res.text[:250]}")
            except Exception as e:
                p_bar.empty()
                st.error(f"❌ त्रुटि: {e}")

with tab2:
    st.subheader("Google Sheet में दर्ज सभी पत्रों की स्थिति")
    if st.button("🔄 सूची रिफ्रेश करें"):
        st.rerun()
    try:
        res = requests.get(GSHEET_URL, params={"action": "list"}, timeout=20)
        if res.status_code == 200 and '"ok"' in res.text:
            records = res.json().get("records", [])
            if records:
                st.dataframe(records, use_container_width=True, hide_index=True)
            else:
                st.info("अभी तक कोई एंट्री दर्ज नहीं है।")
        else:
            st.warning(f"डेटा लोड नहीं हो सका। उत्तर: {res.text[:200]}")
    except Exception as e:
        st.error(f"डेटा लाने में समस्या: {e}")
