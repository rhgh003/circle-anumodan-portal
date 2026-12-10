import streamlit as st
import streamlit.components.v1 as components
import base64
import json
import time
import requests
from datetime import datetime

DEFAULT_GSHEET_URL = "https://script.google.com/macros/s/AKfycbzMTG9igKf6BsFwtl-KhDmeDFK80j-nr4vUi0Lf0wx9fGMTejDpglpS22ELGK4Tjaw/exec"
ADMIN_PASSWORD = "uppcl123"

st.set_page_config(page_title="Circle Anumodan Portal - EDC Barabanki", layout="wide")
st.title("Circle Anumodan Portal — कार्यालय अधीक्षण अभियन्ता, वि०वि०म० बाराबंकी")

with st.sidebar:
    st.header("⚙️ पोर्टल सेटिंग")
    st.info("सभी प्रविष्टियाँ एवं संलग्नक (Supporting PDF) सीधे मण्डल कार्यालय की मास्टर शीट में पुराने डेटा के आगे जुड़ते हैं।")
    gsheet_url = st.text_input("Google Web App URL:", value=DEFAULT_GSHEET_URL)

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

def smart_input(label, key_prefix, default_hi="", placeholder_src="", placeholder_hi=""):
    hi_key = f"{key_prefix}_hi"
    src_key = f"{key_prefix}_src"
    if hi_key not in st.session_state:
        st.session_state[hi_key] = default_hi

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

tab_form, tab_admin = st.tabs(["📝 नया आवेदन / पत्र डेटा भरें (Division Form)", "🔐 मण्डल कार्यालय प्रबंधन (Edit / Delete / Status)"])

with tab_form:
    letter_choice = st.selectbox("योजना ({{योजना}}) चुनें:", letter_options)

    st.markdown("### 1. खण्ड एवं पत्र का विवरण")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        khand_name = st.selectbox("खण्ड का नाम ({{खण्ड}})", khand_options)
    with c2:
        khand_patrank = st.text_input("खण्ड पत्रांक संख्या ({{पत्रांक_संख्या}})")
    with c3:
        dinank = st.text_input("दिनांक ({{दिनांक}})", placeholder="जैसे: 10-12-2026")
    with c4:
        portal_name = st.selectbox("पोर्टल ({{पोर्टल}})", portal_options)

    st.markdown("### 2. संयोजन एवं आवेदक का विवरण")
    naam = smart_input("संयोजन / आवेदक का नाम ({{नाम}}) *", "on_naam", placeholder_src="English या Kruti Dev में लिखें", placeholder_hi="जैसे: रमेश कुमार")
    pata = smart_input("संयोजन स्थल / पता ({{पता}})", "on_pata", placeholder_src="English या Kruti Dev में लिखें", placeholder_hi="जैसे: नवाबगंज, बाराबंकी")

    b1, b2, b3, b4 = st.columns([2, 1, 2, 2])
    with b1:
        bhar = st.text_input("स्वीकृत विद्युत भार ({{भार}})", placeholder="जैसे: 25")
    with b2:
        unit_name = st.selectbox("UNIT ({{UNIT}})", unit_options)
    with b3:
        avedan_sankhya = st.text_input("आवेदन संख्या ({{आवेदन_संख्या}})")
    with b4:
        vidha = smart_input("विधा ({{विधा}})", "on_vidha", placeholder_src="LMV-2 / HV-2", placeholder_hi="जैसे: एल०एम०वी०-2")

    st.markdown("### 3. टी०सी०, धनराशि एवं संलग्नक (Supporting PDF)")
    t1, t2, t3, t4 = st.columns(4)
    with t1:
        st.text_input("योजना का नाम", value=letter_choice, disabled=True)
    with t2:
        tc_patrank = st.text_input("टी०सी० पत्रांक ({{टी0सी0_पत्रांक}})")
    with t3:
        tc_dinank = st.text_input("टी०सी० दिनांक ({{टी0सी0_दिनांक}})", placeholder="जैसे: 05-12-2026")
    with t4:
        dhanrashi = st.text_input("कुल धनराशि रु० ({{धनराशि}})")

    supp_file = st.file_uploader("📎 संलग्नक अपलोड करें (Supporting Document - केवल PDF)", type=["pdf"])
    if supp_file is not None:
        file_kb = round(supp_file.size / 1024, 1)
        st.caption(f"📄 चयनित फ़ाइल: **{supp_file.name}** ({file_kb} KB) — अपलोड के लिए तैयार (0%)")

    st.markdown("---")
    if st.button("☁️ ऑनलाइन डेटा और संलग्नक सबमिट करें", type="primary"):
        if not naam.strip():
            st.error("कृपया 'संयोजन / आवेदक का नाम' ज़रूर भरें।")
        else:
            progress_bar = st.progress(0, text="0% — अपलोड प्रक्रिया शुरू हो रही है...")
            try:
                progress_bar.progress(15, text="15% — फॉर्म का विवरण तैयार किया जा रहा है...")
                timestamp = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
                supp_b64 = ""
                supp_name = ""

                if supp_file is not None:
                    progress_bar.progress(35, text=f"35% — संलग्नक PDF ({supp_file.name}) को पढ़ा और एनकोड किया जा रहा है...")
                    supp_bytes = supp_file.getvalue()
                    supp_b64 = base64.b64encode(supp_bytes).decode("utf-8")
                    supp_name = f"Supp_{naam.strip()}_{supp_file.name}"
                    progress_bar.progress(55, text="55% — संलग्नक तैयार है, अब Google Drive व Sheet पर भेजा जा रहा है...")
                else:
                    progress_bar.progress(50, text="50% — डेटा को Google Sheet पर भेजा जा रहा है...")

                payload = {
                    "action": "create",
                    "timestamp": timestamp,
                    "letter_choice": letter_choice,
                    "khand_name": khand_name,
                    "khand_patrank": khand_patrank,
                    "dinank": dinank,
                    "naam": naam,
                    "pata": pata,
                    "avedan_sankhya": avedan_sankhya,
                    "portal": portal_name,
                    "bhar": bhar,
                    "unit": unit_name,
                    "vidha": vidha,
                    "yojana": letter_choice,
                    "tc_patrank": tc_patrank,
                    "tc_dinank": tc_dinank,
                    "dhanrashi": dhanrashi,
                    "pdf_name": "Pending (Circle Office)",
                    "supp_name": supp_name,
                    "supp_base64": supp_b64,
                    "status": "Not OK"
                }

                progress_bar.progress(75, text="75% — सर्वर पर फ़ाइल अपलोड हो रही है (कृपया प्रतीक्षा करें)...")
                res = requests.post(gsheet_url.strip(), json=payload, timeout=45)
                progress_bar.progress(95, text="95% — Google Sheet से पुष्टि प्राप्त हो रही है...")

                if res.status_code == 200:
                    progress_bar.progress(100, text="100% — अपलोड पूर्ण!")
                    try:
                        resp_json = res.json()
                        sr_assigned = resp_json.get("sr_no", "")
                        st.success(f"✅ 100% अपलोड पूरा! डेटा और संलग्नक दर्ज हो गए हैं। आपका सीरियल नंबर (क्र. सं.): **{sr_assigned}** (Status: Not OK)")
                    except Exception:
                        st.success("✅ 100% अपलोड पूरा! डेटा और संलग्नक Google Sheet में जुड़ गए हैं!")
                else:
                    progress_bar.empty()
                    st.error(f"सबमिट करने में त्रुटि: {res.text}")
            except Exception as e:
                progress_bar.empty()
                st.error(f"Error: {e}")

with tab_admin:
    pwd = st.text_input("🔑 एडमिन पासवर्ड दर्ज करें (Edit / Delete के लिए):", type="password")
    if pwd != ADMIN_PASSWORD:
        st.info("कृपया सही एडमिन पासवर्ड डालें।")
    else:
        st.success("एडमिन मोड सक्रिय है।")
        if st.button("🔄 सभी एंट्री की सूची लोड करें"):
            with st.spinner("सूची लोड हो रही है..."):
                try:
                    res = requests.get(gsheet_url.strip(), params={"action": "list"}, timeout=15)
                    st.session_state["admin_list"] = res.json().get("records", [])
                except Exception as e:
                    st.error(f"सूची लाने में त्रुटि: {e}")

        if "admin_list" in st.session_state and st.session_state["admin_list"]:
            st.dataframe(st.session_state["admin_list"], use_container_width=True)

        st.markdown("---")
        col_a1, col_a2, col_a3 = st.columns([1, 1, 1])
        with col_a1:
            target_sr = st.number_input("क्र. सं. (Serial No.) चुनें:", min_value=1, step=1, key="adm_sr")
        with col_a2:
            st.write("")
            st.write("")
            if st.button("✏️ Edit करने के लिए रिकॉर्ड लाएं"):
                res = requests.get(gsheet_url.strip(), params={"sr_no": target_sr}, timeout=15)
                fetched = res.json()
                if fetched.get("status") == "found":
                    st.session_state["adm_edit"] = fetched
                    st.session_state[f"adm_{target_sr}_naam_hi"] = str(fetched.get("naam", ""))
                    st.session_state[f"adm_{target_sr}_pata_hi"] = str(fetched.get("pata", ""))
                    st.session_state[f"adm_{target_sr}_vidha_hi"] = str(fetched.get("vidha", ""))
                else:
                    st.warning("रिकॉर्ड नहीं मिला।")
        with col_a3:
            st.write("")
            st.write("")
            if st.button("🗑️ इस क्र. सं. को Delete करें"):
                res = requests.post(gsheet_url.strip(), json={"action": "delete", "sr_no": target_sr}, timeout=15)
                if "deleted" in res.text:
                    st.success(f"क्र. सं. {target_sr} डिलीट कर दिया गया है!")
                    st.session_state.pop("adm_edit", None)
                else:
                    st.error("डिलीट करने में त्रुटि।")

        if "adm_edit" in st.session_state:
            ed = st.session_state["adm_edit"]
            sr_t = ed["sr_no"]
            st.markdown(f"### क्र. सं. {sr_t} का विवरण सुधारें")
            e1, e2, e3, e4 = st.columns(4)
            k_i = khand_options.index(ed["khand_name"]) if ed["khand_name"] in khand_options else 0
            p_i = portal_options.index(ed.get("portal", "")) if ed.get("portal", "") in portal_options else 0
            u_i = unit_options.index(ed.get("unit", "")) if ed.get("unit", "") in unit_options else 0
            l_i = letter_options.index(ed["letter_choice"]) if ed["letter_choice"] in letter_options else 0

            with e1:
                e_letter = st.selectbox("योजना", letter_options, index=l_i, key=f"el_{sr_t}")
                e_khand = st.selectbox("खण्ड", khand_options, index=k_i, key=f"ek_{sr_t}")
            with e2:
                e_patrank = st.text_input("खण्ड पत्रांक", value=str(ed["khand_patrank"]), key=f"ep_{sr_t}")
                e_dinank = st.text_input("दिनांक", value=str(ed["dinank"]), key=f"ed_{sr_t}")
            with e3:
                e_portal = st.selectbox("पोर्टल", portal_options, index=p_i, key=f"epo_{sr_t}")
                e_avedan = st.text_input("आवेदन संख्या", value=str(ed["avedan_sankhya"]), key=f"ea_{sr_t}")
            with e4:
                e_bhar = st.text_input("भार", value=str(ed["bhar"]), key=f"eb_{sr_t}")
                e_unit = st.selectbox("UNIT", unit_options, index=u_i, key=f"eu_{sr_t}")

            e_naam = smart_input("नाम", f"adm_{sr_t}_naam", default_hi=str(ed["naam"]))
            e_pata = smart_input("पता", f"adm_{sr_t}_pata", default_hi=str(ed["pata"]))
            e_vidha = smart_input("विधा", f"adm_{sr_t}_vidha", default_hi=str(ed["vidha"]))

            ec1, ec2, ec3, ec4, ec5 = st.columns(5)
            with ec1:
                e_tc = st.text_input("टी०सी० पत्रांक", value=str(ed["tc_patrank"]), key=f"etc_{sr_t}")
            with ec2:
                e_tcd = st.text_input("टी०सी० दिनांक", value=str(ed["tc_dinank"]), key=f"etcd_{sr_t}")
            with ec3:
                e_dhan = st.text_input("धनराशि", value=str(ed["dhanrashi"]), key=f"edh_{sr_t}")
            with ec4:
                e_dno = st.text_input("मण्डल पत्रांक", value=str(ed["dispatch_no"]), key=f"edno_{sr_t}")
            with ec5:
                e_ddt = st.text_input("मण्डल दिनांक", value=str(ed["dispatch_date"]), key=f"eddt_{sr_t}")

            st_idx = 1 if ed.get("work_status") == "OK" else 0
            e_status = st.selectbox("Status (कार्य स्थिति):", ["Not OK", "OK"], index=st_idx, key=f"est_{sr_t}")

            if st.button("💾 संशोधन सेव करें (Update)", type="primary"):
                p_upd = st.progress(20, text="20% — संशोधन भेजा जा रहा है...")
                payload = {
                    "action": "update", "sr_no": sr_t,
                    "timestamp": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
                    "letter_choice": e_letter, "khand_name": e_khand, "khand_patrank": e_patrank,
                    "dinank": e_dinank, "naam": e_naam, "pata": e_pata,
                    "avedan_sankhya": e_avedan, "portal": e_portal, "bhar": e_bhar,
                    "unit": e_unit, "vidha": e_vidha, "yojana": e_letter,
                    "tc_patrank": e_tc, "tc_dinank": e_tcd, "dhanrashi": e_dhan,
                    "dispatch_no": e_dno, "dispatch_date": e_ddt, "status": e_status
                }
                p_upd.progress(70, text="70% — Google Sheet अपडेट हो रही है...")
                requests.post(gsheet_url.strip(), json=payload, timeout=20)
                p_upd.progress(100, text="100% — अपडेट पूरा!")
                st.success("✅ रिकॉर्ड सफलतापूर्वक अपडेट हो गया है!")