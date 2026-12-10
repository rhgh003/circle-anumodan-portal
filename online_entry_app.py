import streamlit as st
import streamlit.components.v1 as components
import requests
import base64
import json
from datetime import datetime, timedelta, timezone

GSHEET_URL = "https://script.google.com/macros/s/AKfycbzMTG9igKf6BsFwtl-KhDmeDFK80j-nr4vUi0Lf0wx9fGMTejDpglpS22ELGK4Tjaw/exec"
MAX_PDF_KB = 300

st.set_page_config(page_title="Circle Anumodan Portal - EDC Barabanki", layout="wide")
st.title("🏛️ Circle Anumodan Portal — कार्यालय अधीक्षण अभियन्ता, वि०वि०म० बाराबंकी")

if "form_reset_id" not in st.session_state:
    st.session_state["form_reset_id"] = 0

if "last_submitted_msg" not in st.session_state:
    st.session_state["last_submitted_msg"] = ""

def reset_all_fields():
    st.session_state["form_reset_id"] += 1

fid = st.session_state["form_reset_id"]

KRUTI_PAIRS = [
    ("ñ", ""), ("Q+Z", "फ़्"), ("sas", "सा"), ("aa", "ा"), (")Z", "र्द्ध"), ("ZZ", "ज़"),
    ("‘", "\""), ("’", "\""), ("“", "'"), ("”", "'"), ("å", "०"), ("ƒ", "१"),
    ("„", "२"), ("…", "३"), ("†", "४"), ("‡", "५"), ("ˆ", "६"), ("‰", "७"),
    ("Š", "८"), ("‹", "९"), ("¶+", "फ़्"), ("d+", "क़"), ("[+k", "ख़"), ("[+", "ख़्"),
    ("x+", "ग़"), ("T+", "ज़्"), ("t+", "ज़"), ("M+", "ड़"), ("<+", "ढ़"), ("Q+", "फ़"),
    (";+", "य़"), ("j+", "ऱ"), ("u+", "ऩ"), ("Ùk", "त्त"), ("Ù", "त्त्"), ("ä", "क्त"),
    ("–", "दृ"), ("—", "कृ"), ("é", "न्न"), ("™", "न्न्"), ("=kk", "=k"), ("f=k", "f="),
    ("à", "ह्न"), ("á", "ह्य"), ("â", "हृ"), ("ã", "ह्म"), ("ºz", "ह्र"), ("º", "ह्"),
    ("í", "द्द"), ("{k", "क्ष"), ("{", "क्ष्"), ("=", "त्र"), ("«", "त्र्"), ("Nî", "छ्य"),
    ("Vî", "ट्य"), ("Bî", "ठ्य"), ("Mî", "ड्य"), ("<î", "ढ्य"), ("|", "द्य"), ("K", "ज्ञ"),
    ("}", "द्व"), ("J", "श्र"), ("Vª", "ट्र"), ("Mª", "ड्र"), ("<ªª", "ढ्र"), ("Nª", "छ्र"),
    ("Ø", "क्र"), ("Ý", "फ्र"), ("nzZ", "र्द्र"), ("æ", "द्र"), ("ç", "प्र"), ("Á", "प्र"),
    ("xz", "ग्र"), ("#", "रु"), (":", "रू"), ("v‚", "ऑ"), ("vks", "ओ"), ("vkS", "औ"),
    ("vk", "आ"), ("v", "अ"), ("b±", "ईं"), ("Ã", "ई"), ("bZ", "ई"), ("b", "इ"),
    ("m", "उ"), ("Å", "ऊ"), (",s", "ऐ"), (",", "ए"), ("_", "ऋ"), ("ô", "क्क"),
    ("d", "क"), ("Dk", "क"), ("D", "क्"), ("[k", "ख"), ("[", "ख्"), ("x", "ग"),
    ("Xk", "ग"), ("X", "ग्"), ("?k", "घ"), ("?", "घ्"), ("³", "ङ"), ("pk", "च"),
    ("p", "च्"), ("N", "छ"), ("t", "ज"), ("Tk", "ज"), ("T", "ज्"), (">", "झ"),
    ("÷", "झ्"), ("¥", "ञ"), ("ê", "ट्ट"), ("ë", "ट्ठ"), ("V", "ट"), ("B", "ठ"),
    ("ì", "ड्ड"), ("ï", "ड्ढ"), ("M+", "ड़"), ("<+", "ढ़"), ("M", "ड"), ("<", "ढ"),
    (".k", "ण"), (".", "ण्"), ("r", "त"), ("Rk", "त"), ("R", "त्"), ("Fk", "थ"),
    ("F", "थ्"), ("n", "द"), ("/", "ध"), ("èk", "ध"), ("è", "ध्"), ("u", "न"),
    ("Uk", "न"), ("U", "न्"), ("i", "प"), ("Ik", "प"), ("I", "प्"), ("Q", "फ"),
    ("¶", "फ्"), ("c", "ब"), ("Ck", "ब"), ("C", "ब्"), ("Hk", "भ"), ("H", "भ्"),
    ("e", "म"), ("Ek", "म"), ("E", "म्"), (";", "य"), ("¸", "य्"), ("j", "र"),
    ("y", "ल"), ("Yk", "ल"), ("Y", "ल्"), ("G", "ळ"), ("o", "व"), ("Ok", "व"),
    ("O", "व्"), ("'k", "श"), ("'", "श्"), ("\"k", "ष"), ("\"", "ष्"), ("l", "स"),
    ("Lk", "स"), ("L", "स्"), ("g", "ह"), ("È", "ीं"), ("z", "्र"), ("Ì", "द्द"),
    ("Í", "ट्ट"), ("Î", "ट्ठ"), ("Ï", "ड्ड"), ("Ñ", "कृ"), ("Ò", "भ"), ("Ó", "्य"),
    ("Ô", "ड्ढ"), ("Ö", "झ्"), ("Ø", "क्र"), ("Ù", "त्त्"), ("Ú", "फ्र"), ("Û", "्य"),
    ("Ü", "श्व"), ("Ý", "फ्र"), ("Þ", "क्ष्"), ("ß", "द्व"), ("à", "ह्न"), ("á", "ह्य"),
    ("â", "हृ"), ("ã", "ह्म"), ("ä", "क्त"), ("å", "०"), ("æ", "द्र"), ("ç", "प्र"),
    ("è", "ध्"), ("é", "न्न"), ("ê", "ट्ट"), ("ë", "ट्ठ"), ("ì", "ड्ड"), ("í", "द्द"),
    ("î", "्य"), ("ï", "ड्ढ"), ("ð", "ध्"), ("ñ", "",), ("ò", "़"), ("ó", "्य"),
    ("ô", "क्क"), ("õ", "क्ष्"), ("ö", "्"), ("÷", "झ्"), ("ø", "्य"), ("ù", "ह्"),
    ("ú", "ः"), ("û", "्र"), ("ü", "ृ"), ("ý", "्र"), ("þ", "्य"), ("ÿ", "्र"),
    ("k", "ा"), ("h", "ी"), ("q", "ु"), ("w", "ू"), ("`", "ृ"), ("s", "े"),
    ("S", "ै"), ("a", "ं"), ("¡", "ँ"), ("%", "ः"), ("W", "ॅ"), ("•", "ऽ"),
    ("·", "ऽ"), ("∙", "ऽ"), ("·", "ऽ"), ("+", "़"), ("\\", "?"), ("~", "्"),
    (";", "य"), ("^", "‘"), ("*", "’"), ("Þ", "“"), ("ß", "”"), ("(", ";"),
    (")", ":"), ("-", "-"), ("/", "ध्"), ("<", "ढ"), (">", "झ"), ("=", "त्र"),
    ("[", "ख्"), ("]", ","), ("{", "क्ष्"), ("}", "द्व"), ("|", "द्य"), ("A", "।")
]

def enable_live_hindi_typing(mode):
    kruti_json = json.dumps(KRUTI_PAIRS)
    js_code = f"""
    <script>
    (function() {{
        const parentDoc = window.parent.document;
        const mode = "{mode}";
        const krutiPairs = {kruti_json};

        function convertKrutiToMangal(text) {{
            if (!text) return "";
            let res = text.replace(/fZ/g, "Zf");
            let arr = res.split("");
            for (let i = 0; i < arr.length - 1; i++) {{
                if (arr[i] === "f") {{
                    arr[i] = arr[i + 1];
                    arr[i + 1] = "ि";
                    i++;
                }}
            }}
            res = arr.join("");
            for (const [k, u] of krutiPairs) {{
                if (k) res = res.split(k).join(u);
            }}
            while (res.includes("Z")) {{
                const idx = res.indexOf("Z");
                if (idx > 0) {{
                    res = res.slice(0, idx - 1) + "र्" + res[idx - 1] + res.slice(idx + 1);
                }} else {{
                    res = res.replace("Z", "र्");
                }}
            }}
            return res;
        }}

        async function transliterateEnglish(text) {{
            if (!text || !text.trim()) return "";
            if (/[\\u0900-\\u097F]/.test(text)) return text;
            try {{
                const url = `https://inputtools.google.com/request?text=${{encodeURIComponent(text)}}&itc=hi-t-i0-und&num=1&cp=0&cs=1&ie=utf-8&oe=utf-8&app=demopage`;
                const res = await fetch(url);
                const data = await res.json();
                if (data[0] === "SUCCESS") return data[1][0][1][0];
            }} catch (e) {{}}
            return text;
        }}

        function setReactInputValue(input, value) {{
            if (!input || input.value === value) return;
            const nativeSetter = Object.getOwnPropertyDescriptor(window.parent.HTMLInputElement.prototype, "value").set;
            nativeSetter.call(input, value);
            input.dispatchEvent(new Event("input", {{ bubbles: true }}));
        }}

        function attachHandlers() {{
            const inputs = parentDoc.querySelectorAll('input[type="text"]');
            inputs.forEach(srcInput => {{
                const label = srcInput.getAttribute('aria-label') || '';
                if (!label.includes('(Type Here)') || srcInput.dataset.modeAttached === mode) return;

                const targetLabel = label.replace('(Type Here)', '(हिन्दी Output)');
                srcInput.dataset.modeAttached = mode;

                let debounceTimer = null;
                let latestReqId = 0;

                srcInput.addEventListener('input', () => {{
                    const val = srcInput.value;
                    const hiInput = parentDoc.querySelector(`input[aria-label="${{targetLabel}}"]`);
                    if (!hiInput) return;

                    if (!val) {{
                        setReactInputValue(hiInput, "");
                        return;
                    }}

                    if (mode === "Kruti Dev 010 → Mangal") {{
                        setReactInputValue(hiInput, convertKrutiToMangal(val));
                    }} else if (mode === "English → Hindi") {{
                        clearTimeout(debounceTimer);
                        const delay = val.endsWith(' ') ? 10 : 180;
                        debounceTimer = setTimeout(async () => {{
                            const reqId = ++latestReqId;
                            const hindiVal = await transliterateEnglish(val);
                            if (reqId === latestReqId) {{
                                const currentHi = parentDoc.querySelector(`input[aria-label="${{targetLabel}}"]`);
                                setReactInputValue(currentHi, hindiVal);
                            }}
                        }}, delay);
                    }}
                }});
            }});
        }}

        attachHandlers();
        const observer = new MutationObserver(attachHandlers);
        observer.observe(parentDoc.body, {{ childList: true, subtree: true }});
    }})();
    </script>
    """
    components.html(js_code, height=0, width=0)

typing_mode = st.radio(
    "⌨️ टाइपिंग मोड चुनें:",
    ["English → Hindi", "Kruti Dev 010 → Mangal", "Direct Mangal (सीधे हिन्दी)"],
    horizontal=True
)

def smart_input(label, key_prefix, placeholder_src="", placeholder_hi=""):
    hi_key = f"{key_prefix}_hi_{fid}"
    src_key = f"{key_prefix}_src_{fid}"

    if typing_mode == "Direct Mangal (सीधे हिन्दी)":
        return st.text_input(f"{label} (हिन्दी)", key=hi_key, placeholder=placeholder_hi)
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.text_input(f"{label} (Type Here)", key=src_key, placeholder=placeholder_src)
        with col2:
            hi_val = st.text_input(f"{label} (हिन्दी Output)", key=hi_key, placeholder=placeholder_hi)
        return hi_val

if typing_mode != "Direct Mangal (सीधे हिन्दी)":
    enable_live_hindi_typing(typing_mode)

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
    naam = smart_input("संयोजन / आवेदक का नाम *", "div_naam", placeholder_src="English या Kruti Dev में लिखें", placeholder_hi="जैसे: रमेश कुमार")
    pata = smart_input("संयोजन स्थल / पता", "div_pata", placeholder_src="English या Kruti Dev में लिखें", placeholder_hi="जैसे: ग्राम-..., बाराबंकी")

    b1, b2, b3, b4 = st.columns([2, 1, 2, 2])
    with b1:
        bhar = st.text_input("स्वीकृत विद्युत भार", key=f"bhar_{fid}", placeholder="जैसे: 25")
    with b2:
        unit_name = st.selectbox("UNIT", unit_options, key=f"unit_{fid}")
    with b3:
        avedan_sankhya = st.text_input("आवेदन संख्या", key=f"avedan_{fid}")
    with b4:
        vidha = smart_input("विधा", "div_vidha", placeholder_src="LMV-2 / HV-2", placeholder_hi="जैसे: एल०एम०वी०-2")

    st.markdown("### 3. टी०सी०, धनराशि एवं संलग्नक (Supporting Document)")
    t1, t2, t3 = st.columns(3)
    with t1:
        tc_patrank = st.text_input("टी०सी० पत्रांक", key=f"tc_no_{fid}")
    with t2:
        tc_dinank = st.text_input("टी०सी० दिनांक", key=f"tc_dt_{fid}", placeholder="DD-MM-YYYY")
    with t3:
        dhanrashi = st.text_input("कुल धनराशि (रु०)", key=f"dhan_{fid}")

    supp_upload = st.file_uploader(
        f"📎 संलग्नक PDF अपलोड करें (अधिकतम {MAX_PDF_KB} KB — केवल PDF)",
        type=["pdf"],
        max_upload_size=1,
        key=f"supp_pdf_{fid}"
    )

    pdf_too_large = False
    if supp_upload is not None:
        file_kb = round(supp_upload.size / 1024, 1)
        if file_kb > MAX_PDF_KB:
            pdf_too_large = True
            st.error(f"❌ चुनी गई फ़ाइल **{supp_upload.name}** का साइज **{file_kb} KB** है, जो **{MAX_PDF_KB} KB** की सीमा से अधिक है। कृपया PDF को कंप्रेस करके 300 KB से कम की फ़ाइल अपलोड करें।")
        else:
            st.success(f"📄 चयनित फ़ाइल: **{supp_upload.name}** ({file_kb} KB) — अपलोड के लिए उपयुक्त")

    st.markdown("---")
    if st.button("🚀 मण्डल कार्यालय को भेजें (Submit Entry)", type="primary"):
        if not naam.strip():
            st.error("⚠️ कृपया 'संयोजन / आवेदक का नाम' ज़रूर भरें।")
        elif pdf_too_large:
            st.error(f"⚠️ कृपया पहले {MAX_PDF_KB} KB से छोटी PDF फ़ाइल चुनें (या बड़ी फ़ाइल हटा दें)।")
        else:
            p_bar = st.progress(10, text="10% — डेटा तैयार किया जा रहा है...")
            try:
                ist = timezone(timedelta(hours=5, minutes=30))
                timestamp = datetime.now(ist).strftime("%d-%m-%Y %H:%M:%S")

                p_bar.progress(40, text="40% — Google Sheet में एंट्री दर्ज की जा रही है...")
                payload_text = {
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
                    "supp_name": "",
                    "supp_base64": "",
                    "status": "Not OK"
                }

                # स्टेप 1: मुख्य डेटा को सीधे GET से सेव करें (100% Redirect-proof)
                res = requests.get(
                    GSHEET_URL,
                    params={"action": "create", "payload": json.dumps(payload_text, ensure_ascii=False)},
                    timeout=30
                )

                if res.status_code == 200 and '"created"' in res.text:
                    resp_json = res.json()
                    sr_no = resp_json.get("sr_no", "")
                    supp_status_note = ""

                    # स्टेप 2: यदि 300 KB तक की PDF चुनी गई है तो उसे अलग से अपलोड करें
                    if supp_upload is not None:
                        p_bar.progress(75, text="75% — Supporting PDF Drive पर अपलोड हो रही है...")
                        supp_bytes = supp_upload.getvalue()
                        supp_b64 = base64.b64encode(supp_bytes).decode("utf-8")
                        safe_naam = "".join(c for c in naam if c.isalnum() or c in (" ", "_", "-")).strip() or "Doc"
                        supp_name = f"Supp_{safe_naam}_{supp_upload.name}"

                        res_pdf = requests.post(
                            GSHEET_URL,
                            data=json.dumps({
                                "action": "attach_supp",
                                "sr_no": sr_no,
                                "supp_name": supp_name,
                                "supp_base64": supp_b64
                            }),
                            headers={"Content-Type": "text/plain;charset=utf-8"},
                            timeout=45
                        )
                        if res_pdf.status_code == 200 and '"attached"' in res_pdf.text:
                            supp_status_note = " एवं संलग्नक PDF भी जुड़ गई है।"
                        else:
                            supp_status_note = " (⚠️ एंट्री सेव हो गई है, लेकिन PDF अपलोड नहीं हो सकी।)"

                    p_bar.progress(100, text="100% — पूर्ण!")
                    st.session_state["last_submitted_msg"] = (
                        f"✅ एंट्री सफलतापूर्वक सबमिट हो गई है! आपका क्र. सं. (Serial No.): **{sr_no}** है{supp_status_note}"
                    )
                    reset_all_fields()
                    st.rerun()
                else:
                    p_bar.empty()
                    st.error(f"❌ सबमिट विफल रहा (HTTP {res.status_code})। सर्वर उत्तर: {res.text[:300]}")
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
            st.warning(f"डेटा लोड नहीं हो सका। उत्तर: {res.text[:250]}")
    except Exception as e:
        st.error(f"डेटा लाने में समस्या: {e}")
