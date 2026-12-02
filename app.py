import pickle
import io
import json
import streamlit as st
import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

import database as db
from utils import extract_urls, scan_urls, phishing_score, spam_risk_score, risk_level, sender_reputation
from chatbot import chatbot_reply
from gmail_integration import fetch_gmail_emails

nltk.download("stopwords", quiet=True)
stemmer = PorterStemmer()
stop_words = set(stopwords.words("english"))

st.set_page_config(page_title="AI Spam Alert System", page_icon="📧", layout="wide")

LANG_NAMES = {"en": "English", "hi": "Hindi (हिंदी)", "gu": "Gujarati (ગુજરાતી)"}

BG_IMAGE_URL = "https://d2u1z1lopyfwlx.cloudfront.net/thumbnails/05d5b4a5-57de-5afc-8006-9dff5b245b0b/33db8e2f-3a4b-58fc-a917-7b49aa8312f6.jpg"

TR = {
    "en": {
        "title": "AI-Based Spam Email Alert System",
        "subtitle": "Real-Time AI Email Protection",
        "login": "Login", "register": "Registration", "forgot": "Forgot Password",
        "welcome": "Welcome Back",
        "welcome_sub": "Login to continue to your dashboard",
        "user_or_email": "Username or Email", "ph_user_or_email": "Enter username or email",
        "password": "Password", "ph_password": "Enter your password",
        "btn_login": "Login",
        "create_acc": "Create New Account", "create_sub": "Register to start protecting your inbox",
        "username": "Username", "ph_username": "Choose a unique username",
        "email": "Email", "ph_email": "name@example.com",
        "ph_new_pass": "Minimum 4 characters",
        "btn_register": "Register",
        "reset_title": "Reset Password", "reset_sub": "Enter your registered email and a new password",
        "reg_email": "Registered Email", "new_password": "New Password",
        "btn_reset": "Reset Password",
        "err_login": "Wrong username/email or password. Please try again.",
        "warn_both": "Please fill in both fields.",
        "warn_all": "Please fill in all fields.",
        "err_email": "Please enter a valid email address.",
        "err_passlen": "Password must be at least 4 characters.",
        "ok_reg": "Account created. Please login from the Login tab.",
        "ok_reset": "Password updated. Please login from the Login tab.",
        "err_noemail": "This email is not registered.",
        "dash": "Dashboard", "detect": "Detect Spam Emails", "gmail": "Gmail Integration",
        "history": "Email History", "lists": "Blacklist / Whitelist", "reports": "Reports & PDF",
        "chat": "AI Safety Chatbot", "admin": "Admin Panel",
        "menu": "Menu", "logout": "Logout",
        "total_scanned": "Total Scanned", "spam_detected": "Spam Detected",
        "phishing_found": "Phishing Found", "avg_risk": "Avg Risk Score",
        "model_perf": "Model Performance", "best_model": "Best Model", "accuracy": "Accuracy",
        "sender_email": "Sender Email", "email_content": "Email Content",
        "ph_content": "Paste the email content here...",
        "btn_analyze": "Analyze Email",
        "warn_empty": "Please enter the email text.",
        "ml_pred": "ML Prediction", "risk_score": "Spam Risk Score", "sender_rep": "Sender Reputation",
        "alert_spam": "SPAM ALERT! Do not click any links in this email.",
        "alert_mid": "Suspicious email. Be careful.",
        "alert_safe": "This email looks safe.",
        "risk_level": "Risk Level",
        "phish_kw": "Phishing keywords found", "risky_urls": "Risky URLs detected",
        "blocked": "This sender is in your blacklist.",
        "no_records": "No detection records yet.",
        "fetch": "Fetch Latest Emails", "gmail_addr": "Gmail Address", "gmail_pass": "Gmail App Password",
        "gmail_info": "Google Account > Security > enable 2-Step Verification > create an App Password and use it here.",
        "update": "Update Record", "delete": "Delete Record", "download_csv": "Download CSV",
        "download_pdf": "Download PDF Report",
        "chat_ph": "Type your question...",
        "users": "Users", "all_det": "All Detections", "total_users": "Total Users",
    },
    "hi": {
        "title": "एआई आधारित स्पैम ईमेल अलर्ट सिस्टम",
        "subtitle": "रियल-टाइम एआई ईमेल सुरक्षा",
        "login": "लॉगिन", "register": "रजिस्ट्रेशन", "forgot": "पासवर्ड भूल गए",
        "welcome": "वापसी पर स्वागत है",
        "welcome_sub": "अपने डैशबोर्ड पर जाने के लिए लॉगिन करें",
        "user_or_email": "यूज़रनेम या ईमेल", "ph_user_or_email": "यूज़रनेम या ईमेल दर्ज करें",
        "password": "पासवर्ड", "ph_password": "अपना पासवर्ड दर्ज करें",
        "btn_login": "लॉगिन करें",
        "create_acc": "नया खाता बनाएँ", "create_sub": "अपने इनबॉक्स की सुरक्षा शुरू करने के लिए रजिस्टर करें",
        "username": "यूज़रनेम", "ph_username": "एक अनोखा यूज़रनेम चुनें",
        "email": "ईमेल", "ph_email": "name@example.com",
        "ph_new_pass": "कम से कम 4 अक्षर",
        "btn_register": "रजिस्टर करें",
        "reset_title": "पासवर्ड रीसेट करें", "reset_sub": "अपना पंजीकृत ईमेल और नया पासवर्ड दर्ज करें",
        "reg_email": "पंजीकृत ईमेल", "new_password": "नया पासवर्ड",
        "btn_reset": "पासवर्ड रीसेट करें",
        "err_login": "यूज़रनेम/ईमेल या पासवर्ड गलत है। कृपया फिर से प्रयास करें।",
        "warn_both": "कृपया दोनों फ़ील्ड भरें।",
        "warn_all": "कृपया सभी फ़ील्ड भरें।",
        "err_email": "कृपया सही ईमेल पता दर्ज करें।",
        "err_passlen": "पासवर्ड कम से कम 4 अक्षरों का होना चाहिए।",
        "ok_reg": "खाता बन गया। कृपया लॉगिन टैब से लॉगिन करें।",
        "ok_reset": "पासवर्ड अपडेट हो गया। कृपया लॉगिन टैब से लॉगिन करें।",
        "err_noemail": "यह ईमेल पंजीकृत नहीं है।",
        "dash": "डैशबोर्ड", "detect": "स्पैम ईमेल पहचानें", "gmail": "जीमेल इंटीग्रेशन",
        "history": "ईमेल इतिहास", "lists": "ब्लैकलिस्ट / व्हाइटलिस्ट", "reports": "रिपोर्ट्स और पीडीएफ",
        "chat": "एआई सेफ्टी चैटबॉट", "admin": "एडमिन पैनल",
        "menu": "मेनू", "logout": "लॉगआउट",
        "total_scanned": "कुल स्कैन", "spam_detected": "स्पैम मिले",
        "phishing_found": "फ़िशिंग मिले", "avg_risk": "औसत जोखिम स्कोर",
        "model_perf": "मॉडल प्रदर्शन", "best_model": "सर्वश्रेष्ठ मॉडल", "accuracy": "सटीकता",
        "sender_email": "भेजने वाले का ईमेल", "email_content": "ईमेल की सामग्री",
        "ph_content": "ईमेल की सामग्री यहाँ पेस्ट करें...",
        "btn_analyze": "ईमेल का विश्लेषण करें",
        "warn_empty": "कृपया ईमेल का टेक्स्ट दर्ज करें।",
        "ml_pred": "एमएल पूर्वानुमान", "risk_score": "स्पैम जोखिम स्कोर", "sender_rep": "प्रेषक की साख",
        "alert_spam": "स्पैम अलर्ट! इस ईमेल के किसी भी लिंक पर क्लिक न करें।",
        "alert_mid": "संदिग्ध ईमेल। सावधान रहें।",
        "alert_safe": "यह ईमेल सुरक्षित लग रहा है।",
        "risk_level": "जोखिम स्तर",
        "phish_kw": "फ़िशिंग शब्द मिले", "risky_urls": "जोखिम भरे यूआरएल मिले",
        "blocked": "यह प्रेषक आपकी ब्लैकलिस्ट में है।",
        "no_records": "अभी कोई रिकॉर्ड नहीं है।",
        "fetch": "नवीनतम ईमेल लाएँ", "gmail_addr": "जीमेल पता", "gmail_pass": "जीमेल ऐप पासवर्ड",
        "gmail_info": "Google Account > Security > 2-Step Verification चालू करें > App Password बनाकर यहाँ उपयोग करें।",
        "update": "रिकॉर्ड अपडेट करें", "delete": "रिकॉर्ड हटाएँ", "download_csv": "सीएसवी डाउनलोड करें",
        "download_pdf": "पीडीएफ रिपोर्ट डाउनलोड करें",
        "chat_ph": "अपना प्रश्न लिखें...",
        "users": "उपयोगकर्ता", "all_det": "सभी डिटेक्शन", "total_users": "कुल उपयोगकर्ता",
    },
    "gu": {
        "title": "એઆઈ આધારિત સ્પામ ઈમેલ એલર્ટ સિસ્ટમ",
        "subtitle": "રિયલ-ટાઈમ એઆઈ ઈમેલ સુરક્ષા",
        "login": "લૉગિન", "register": "રજીસ્ટ્રેશન", "forgot": "પાસવર્ડ ભૂલી ગયા",
        "welcome": "ફરી સ્વાગત છે",
        "welcome_sub": "તમારા ડેશબોર્ડ પર જવા માટે લૉગિન કરો",
        "user_or_email": "યુઝરનેમ અથવા ઈમેલ", "ph_user_or_email": "યુઝરનેમ અથવા ઈમેલ દાખલ કરો",
        "password": "પાસવર્ડ", "ph_password": "તમારો પાસવર્ડ દાખલ કરો",
        "btn_login": "લૉગિન કરો",
        "create_acc": "નવું એકાઉન્ટ બનાવો", "create_sub": "તમારા ઇનબૉક્સની સુરક્ષા શરૂ કરવા રજીસ્ટર કરો",
        "username": "યુઝરનેમ", "ph_username": "એક અનોખું યુઝરનેમ પસંદ કરો",
        "email": "ઈમેલ", "ph_email": "name@example.com",
        "ph_new_pass": "ઓછામાં ઓછા 4 અક્ષર",
        "btn_register": "રજીસ્ટર કરો",
        "reset_title": "પાસવર્ડ રીસેટ કરો", "reset_sub": "તમારો નોંધાયેલ ઈમેલ અને નવો પાસવર્ડ દાખલ કરો",
        "reg_email": "નોંધાયેલ ઈમેલ", "new_password": "નવો પાસવર્ડ",
        "btn_reset": "પાસવર્ડ રીસેટ કરો",
        "err_login": "યુઝરનેમ/ઈમેલ અથવા પાસવર્ડ ખોટો છે. ફરી પ્રયાસ કરો.",
        "warn_both": "કૃપા કરીને બંને ફીલ્ડ ભરો.",
        "warn_all": "કૃપા કરીને બધા ફીલ્ડ ભરો.",
        "err_email": "કૃપા કરીને સાચું ઈમેલ સરનામું દાખલ કરો.",
        "err_passlen": "પાસવર્ડ ઓછામાં ઓછા 4 અક્ષરનો હોવો જોઈએ.",
        "ok_reg": "એકાઉન્ટ બની ગયું. કૃપા કરીને લૉગિન ટૅબથી લૉગિન કરો.",
        "ok_reset": "પાસવર્ડ અપડેટ થયો. કૃપા કરીને લૉગિન ટૅબથી લૉગિન કરો.",
        "err_noemail": "આ ઈમેલ નોંધાયેલ નથી.",
        "dash": "ડેશબોર્ડ", "detect": "સ્પામ ઈમેલ શોધો", "gmail": "જીમેલ ઈન્ટીગ્રેશન",
        "history": "ઈમેલ હિસ્ટ્રી", "lists": "બ્લેકલિસ્ટ / વ્હાઇટલિસ્ટ", "reports": "રિપોર્ટ્સ અને પીડીએફ",
        "chat": "એઆઈ સેફ્ટી ચેટબોટ", "admin": "એડમિન પેનલ",
        "menu": "મેનુ", "logout": "લૉગઆઉટ",
        "total_scanned": "કુલ સ્કેન", "spam_detected": "સ્પામ મળ્યા",
        "phishing_found": "ફિશિંગ મળ્યા", "avg_risk": "સરેરાશ જોખમ સ્કોર",
        "model_perf": "મૉડલ પરફોર્મન્સ", "best_model": "શ્રેષ્ઠ મૉડલ", "accuracy": "ચોકસાઈ",
        "sender_email": "મોકલનારનો ઈમેલ", "email_content": "ઈમેલની સામગ્રી",
        "ph_content": "ઈમેલની સામગ્રી અહીં પેસ્ટ કરો...",
        "btn_analyze": "ઈમેલનું વિશ્લેષણ કરો",
        "warn_empty": "કૃપા કરીને ઈમેલ ટેક્સ્ટ દાખલ કરો.",
        "ml_pred": "એમએલ અનુમાન", "risk_score": "સ્પામ જોખમ સ્કોર", "sender_rep": "મોકલનારની શાખ",
        "alert_spam": "સ્પામ એલર્ટ! આ ઈમેલની કોઈ લિંક પર ક્લિક ન કરો.",
        "alert_mid": "શંકાસ્પદ ઈમેલ. સાવચેત રહો.",
        "alert_safe": "આ ઈમેલ સુરક્ષિત લાગે છે.",
        "risk_level": "જોખમ સ્તર",
        "phish_kw": "ફિશિંગ શબ્દો મળ્યા", "risky_urls": "જોખમી યુઆરએલ મળ્યા",
        "blocked": "આ મોકલનાર તમારી બ્લેકલિસ્ટમાં છે.",
        "no_records": "હજુ કોઈ રેકોર્ડ નથી.",
        "fetch": "તાજેતરના ઈમેલ લાવો", "gmail_addr": "જીમેલ સરનામું", "gmail_pass": "જીમેલ એપ પાસવર્ડ",
        "gmail_info": "Google Account > Security > 2-Step Verification ચાલુ કરો > App Password બનાવી અહીં વાપરો.",
        "update": "રેકોર્ડ અપડેટ કરો", "delete": "રેકોર્ડ ડિલીટ કરો", "download_csv": "સીએસવી ડાઉનલોડ કરો",
        "download_pdf": "પીડીએફ રિપોર્ટ ડાઉનલોડ કરો",
        "chat_ph": "તમારો પ્રશ્ન લખો...",
        "users": "યુઝર્સ", "all_det": "બધા ડિટેક્શન", "total_users": "કુલ યુઝર્સ",
    },
}

THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+Devanagari:wght@400;500;600;700&family=Noto+Sans+Gujarati:wght@400;500;600;700&display=swap');

html, body, [class*="css"], .stApp, .stMarkdown, p, label, input, textarea, button, h1, h2, h3, h4, span, div {
    font-family: 'Inter', 'Noto Sans Devanagari', 'Noto Sans Gujarati', 'Segoe UI', sans-serif !important;
}
.stApp { background: #f7f8fc; color: #1a1a2e; }
[data-testid="stHeader"] { background: transparent; }
h1, h2, h3, h4 { color: #1a1a2e; }
label, p, span { color: #2d2d44; }
h1 { font-weight: 800; letter-spacing: -0.5px; }

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
}
section[data-testid="stSidebar"] * { color: #ffffff !important; }
section[data-testid="stSidebar"] div[data-baseweb="select"] * { color: #1a1a2e !important; }

div[data-baseweb="tab-list"] { justify-content: center; gap: 8px; border-bottom: 1px solid #e4e6f0; }
button[data-baseweb="tab"] { font-size: 16px; font-weight: 600; color: #6b7280; }
button[data-baseweb="tab"][aria-selected="true"] { color: #4f46e5; }
div[data-baseweb="tab-highlight"] { background-color: #4f46e5 !important; }

div[data-testid="stForm"] {
    background: #ffffff; border: 1px solid #e4e6f0; border-radius: 18px;
    padding: 28px 30px; max-width: 520px; margin: 18px auto;
    box-shadow: 0 10px 35px rgba(79,70,229,0.12);
}
.form-title { font-size: 22px; font-weight: 700; color: #1a1a2e; margin: 0 0 2px 0; }
.form-sub { font-size: 14px; color: #6b7280; margin-bottom: 16px; }

div[data-baseweb="input"], div[data-baseweb="base-input"], div[data-baseweb="select"] > div {
    border-radius: 10px !important; background: #f7f8fc !important; border-color: #d5d8e4 !important;
}
input, textarea { color: #1a1a2e !important; }

.stButton > button, div[data-testid="stFormSubmitButton"] > button, .stDownloadButton > button {
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
    color: #ffffff !important; border: none;
    border-radius: 10px; height: 48px; font-size: 16px; font-weight: 700; width: 100%;
    transition: all 0.25s ease;
    box-shadow: 0 6px 18px rgba(79,70,229,0.35);
}
.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 25px rgba(79,70,229,0.45);
}

div[data-testid="stMetric"] {
    background: #ffffff; border: 1px solid #e4e6f0; border-radius: 14px; padding: 16px 18px;
    box-shadow: 0 4px 14px rgba(26,26,46,0.06);
}
div[data-testid="stMetric"] label, div[data-testid="stMetric"] p { color: #6b7280 !important; }
div[data-testid="stMetric"] div[data-testid="stMetricValue"] { color: #4f46e5 !important; font-weight: 800; }
</style>
"""

LOGIN_BG_CSS = """
<style>
.stApp {
    background-image: linear-gradient(rgba(15,15,35,0.35), rgba(15,15,35,0.55)), url('__BG__');
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    background-attachment: fixed;
}
.hero { text-align: center; padding: 30px 10px 6px 10px; }
.hero-title {
    font-size: 38px; font-weight: 800; color: #ffffff !important;
    letter-spacing: -0.5px; margin: 0;
    text-shadow: 0 3px 15px rgba(0,0,0,0.65);
}
.hero-sub {
    font-size: 17px; color: #e8e8ff !important; margin-top: 8px; margin-bottom: 20px;
    text-shadow: 0 2px 10px rgba(0,0,0,0.6);
}
.hero-badge {
    display: inline-block; background: linear-gradient(135deg, #4f46e5, #7c3aed);
    color: #ffffff !important; padding: 6px 18px; border-radius: 20px;
    font-size: 13px; font-weight: 700; letter-spacing: 1px; margin-bottom: 14px;
    box-shadow: 0 4px 15px rgba(79,70,229,0.5);
}
div[data-testid="stForm"] {
    background: rgba(255,255,255,0.97) !important;
    border: none; border-radius: 20px;
    box-shadow: 0 25px 60px rgba(0,0,0,0.5) !important;
}
div[data-testid="stForm"] .form-title { color: #1a1a2e !important; }
div[data-testid="stForm"] .form-sub { color: #6b7280 !important; }
div[data-testid="stForm"] label { color: #2d2d44 !important; text-shadow: none; }

div[data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.95); border-radius: 14px;
    padding: 4px; box-shadow: 0 6px 20px rgba(0,0,0,0.25);
}
button[data-baseweb="tab"] { color: #4b5563 !important; }
button[data-baseweb="tab"][aria-selected="true"] { color: #4f46e5 !important; }

div[data-baseweb="select"] > div { background: rgba(255,255,255,0.95) !important; }
div[data-baseweb="select"] label { color: #ffffff !important; text-shadow: 0 1px 5px rgba(0,0,0,0.55); }
</style>
""".replace("__BG__", BG_IMAGE_URL)


def clean_text(text):
    text = str(text).lower()
    text = "".join(ch for ch in text if ch.isalnum() or ch.isspace())
    words = [stemmer.stem(w) for w in text.split() if w not in stop_words]
    return " ".join(words)


@st.cache_resource
def load_model():
    with open("spam_model.pkl", "rb") as f:
        return pickle.load(f)


def make_pdf_report(df, username):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
    except ImportError:
        return None
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = [Paragraph(f"Spam Detection Report - {username}", styles["Title"]), Spacer(1, 12)]
    rows = [["ID", "Prediction", "Risk Score", "Phishing", "Date"]]
    for _, r in df.head(30).iterrows():
        rows.append([str(r["id"]), str(r["prediction"]), str(r["risk_score"]),
                     "Yes" if r["phishing"] else "No", str(r["detected_at"])[:19]])
    t = Table(rows)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4f46e5")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
    ]))
    elements.append(t)
    doc.build(elements)
    buf.seek(0)
    return buf


def lang_code_from_name(name):
    for k, v in LANG_NAMES.items():
        if v == name:
            return k
    return "en"


def spam_probability(vec):
    if hasattr(model, "predict_proba"):
        return model.predict_proba(vec)[0][1]
    return 1 / (1 + 2.718281828 ** (-model.decision_function(vec)[0]))


def predict_spam(vec):
    threshold = data.get("threshold", 0.5)
    prob = spam_probability(vec)
    prediction = "SPAM" if prob >= threshold else "NOT SPAM"
    return prediction, prob, threshold


db.init_db()
data = load_model()
model, vectorizer = data["model"], data["vectorizer"]

if "user" not in st.session_state:
    st.session_state.user = None
if "lang" not in st.session_state:
    st.session_state.lang = "en"
if "chat" not in st.session_state:
    st.session_state.chat = []

st.markdown(THEME_CSS, unsafe_allow_html=True)

if st.session_state.user is None:
    st.markdown(LOGIN_BG_CSS, unsafe_allow_html=True)

    sel_col = st.columns([3, 1])[1]
    with sel_col:
        lang_name = st.selectbox("🌐 Language / भाषा / ભાષા",
            list(LANG_NAMES.values()),
            index=list(LANG_NAMES.keys()).index(st.session_state.lang),
            key="langsel")
    st.session_state.lang = lang_code_from_name(lang_name)
    T = TR[st.session_state.lang]

    st.markdown(f'<div class="hero">'
                f'<span class="hero-badge">🛡️ {T["subtitle"]}</span>'
                f'<p class="hero-title">📧 {T["title"]}</p>'
                f'<p class="hero-sub">AI + Machine Learning thi tamnu inbox 24/7 surakshit rahe</p>'
                f'</div>', unsafe_allow_html=True)

    tab_login, tab_reg, tab_forgot = st.tabs(
        [f"🔐 {T['login']}", f"📝 {T['register']}", f"🔑 {T['forgot']}"])

    with tab_login:
        with st.form("login_form"):
            st.markdown(f'<p class="form-title">{T["welcome"]}</p><p class="form-sub">{T["welcome_sub"]}</p>',
                        unsafe_allow_html=True)
            u = st.text_input(T["user_or_email"], placeholder=T["ph_user_or_email"])
            p = st.text_input(T["password"], type="password", placeholder=T["ph_password"])
            submit = st.form_submit_button(T["btn_login"], use_container_width=True)
        if submit:
            if u and p:
                ok, usr = db.login_user(u.strip(), p)
                if ok:
                    st.session_state.user = usr
                    st.rerun()
                else:
                    st.error(T["err_login"])
            else:
                st.warning(T["warn_both"])

    with tab_reg:
        with st.form("reg_form"):
            st.markdown(f'<p class="form-title">{T["create_acc"]}</p><p class="form-sub">{T["create_sub"]}</p>',
                        unsafe_allow_html=True)
            ru = st.text_input(T["username"], placeholder=T["ph_username"])
            re_ = st.text_input(T["email"], placeholder=T["ph_email"])
            rp = st.text_input(T["password"], type="password", placeholder=T["ph_new_pass"])
            rsubmit = st.form_submit_button(T["btn_register"], use_container_width=True)
        if rsubmit:
            if ru and re_ and rp:
                if "@" not in re_ or "." not in re_:
                    st.error(T["err_email"])
                elif len(rp) < 4:
                    st.error(T["err_passlen"])
                else:
                    ok, msg = db.register_user(ru.strip(), re_.strip(), rp)
                    if ok:
                        st.success(T["ok_reg"])
                    else:
                        st.error(msg)
            else:
                st.warning(T["warn_all"])

    with tab_forgot:
        with st.form("forgot_form"):
            st.markdown(f'<p class="form-title">{T["reset_title"]}</p><p class="form-sub">{T["reset_sub"]}</p>',
                        unsafe_allow_html=True)
            fe = st.text_input(T["reg_email"], placeholder=T["ph_email"])
            np1 = st.text_input(T["new_password"], type="password", placeholder=T["ph_new_pass"])
            fsubmit = st.form_submit_button(T["btn_reset"], use_container_width=True)
        if fsubmit:
            if fe and np1:
                if db.get_user_by_email(fe.strip()):
                    db.update_password(fe.strip(), np1)
                    st.success(T["ok_reset"])
                else:
                    st.error(T["err_noemail"])
            else:
                st.warning(T["warn_both"])
    st.stop()

user = st.session_state.user
blacklist_df = db.get_list("blacklist", user["id"])
whitelist_df = db.get_list("whitelist", user["id"])

st.sidebar.title(f"👤 {user['username']} ({user['role']})")
lang_name = st.sidebar.selectbox("🌐 Language / भाषा / ભાષા",
    list(LANG_NAMES.values()),
    index=list(LANG_NAMES.keys()).index(st.session_state.lang))
st.session_state.lang = lang_code_from_name(lang_name)
T = TR[st.session_state.lang]

page_keys = ["dash", "detect", "gmail", "history", "lists", "reports", "chat"]
if user["role"] == "admin":
    page_keys.append("admin")
page = st.sidebar.radio(T["menu"], page_keys, format_func=lambda k: T[k])
if st.sidebar.button("🚪 " + T["logout"]):
    st.session_state.user = None
    st.rerun()

if page == "dash":
    st.title("📊 " + T["dash"])
    hist = db.get_history(user["id"])
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(T["total_scanned"], len(hist))
    c2.metric(T["spam_detected"], len(hist[hist["prediction"] == "SPAM"]) if len(hist) else 0)
    c3.metric(T["phishing_found"], int(hist["phishing"].sum()) if len(hist) else 0)
    c4.metric(T["avg_risk"], f"{(hist['risk_score'].mean() if len(hist) else 0):.1f}")
    st.subheader(T["model_perf"])
    comp = pd.DataFrame(data["comparison"]).T
    st.dataframe(comp, use_container_width=True)
    st.bar_chart(comp[["accuracy", "precision", "recall", "f1"]])
    st.info(f"**{T['best_model']}:** {data['model_name']} | {T['accuracy']}: {data['accuracy']*100:.2f}%")

elif page == "detect":
    st.title("🔍 " + T["detect"])
    c1, c2 = st.columns([3, 1])
    sender = c2.text_input(T["sender_email"], placeholder="sender@example.com")
    email_text = c1.text_area(T["email_content"], height=200, placeholder=T["ph_content"])
    if st.button(T["btn_analyze"], use_container_width=True):
        if email_text.strip() == "":
            st.warning(T["warn_empty"])
        else:
            vec = vectorizer.transform([clean_text(email_text)])
            prediction, sp, threshold = predict_spam(vec)
            urls = extract_urls(email_text)
            risky = scan_urls(urls)
            ph_score, hits, _ = phishing_score(email_text)
            rep, _rc = sender_reputation(sender, blacklist_df, whitelist_df)
            score = spam_risk_score(sp, ph_score, risky)
            level, _c = risk_level(score)

            st.markdown("---")
            a1, a2, a3 = st.columns(3)
            a1.metric(T["ml_pred"], prediction, f"{sp*100:.1f}%")
            a2.metric(T["risk_score"], f"{score}/100", level)
            a3.metric(T["sender_rep"], rep.split(" (")[0], f"phishing: {ph_score}/100")

            if prediction == "SPAM" or level == "HIGH":
                st.error(f"🚨 {T['alert_spam']} ({T['risk_level']}: {level} - {score}/100)")
            elif level == "MEDIUM":
                st.warning(f"⚠️ {T['alert_mid']} ({T['risk_level']}: {level} - {score}/100)")
            else:
                st.success(f"✅ {T['alert_safe']} ({T['risk_level']}: {level} - {score}/100)")

            if hits:
                st.markdown(f"**{T['phish_kw']}:** " + ", ".join(hits))
            if risky:
                st.markdown(f"**{T['risky_urls']}:**")
                for r in risky:
                    st.markdown(f"- `{r['url']}` → {', '.join(r['reasons'])}")
            if rep.startswith("BLOCKED"):
                st.error("⛔ " + T["blocked"])

            db.save_detection(user["id"], email_text, sender, prediction, score,
                              1 if ph_score >= 40 else 0, json.dumps(urls))

elif page == "gmail":
    st.title("📬 " + T["gmail"])
    st.info(T["gmail_info"])
    g1, g2 = st.columns(2)
    gmail_id = g1.text_input(T["gmail_addr"], placeholder="you@gmail.com")
    app_pass = g2.text_input(T["gmail_pass"], type="password")
    if st.button(T["fetch"]):
        mails = fetch_gmail_emails(gmail_id, app_pass, limit=10)
        if mails and "error" in mails[0]:
            st.error(mails[0]["error"])
        else:
            for m in mails:
                with st.expander(f"✉️ {m['subject']} — {m['sender']}"):
                    body_all = m["subject"] + " " + m["body"]
                    vec = vectorizer.transform([clean_text(body_all)])
                    pred, sp, threshold = predict_spam(vec)
                    ph, _, _ = phishing_score(body_all)
                    score = spam_risk_score(sp, ph, scan_urls(extract_urls(m["body"])))
                    level, _c = risk_level(score)
                    if pred == "SPAM" or level == "HIGH":
                        st.error(f"🚨 {T['risk_score']}: {score}/100 ({level})")
                    else:
                        st.success(f"✅ {T['risk_score']}: {score}/100 ({level})")
                    st.write(m["body"][:500])
                    db.save_detection(user["id"], body_all, m["sender"], pred, score,
                                      1 if ph >= 40 else 0, json.dumps(extract_urls(m["body"])))

elif page == "history":
    st.title("🗂️ " + T["history"])
    hist = db.get_history(user["id"])
    if len(hist) == 0:
        st.info(T["no_records"])
    else:
        st.dataframe(hist[["id", "sender", "prediction", "risk_score", "phishing", "detected_at"]],
                     use_container_width=True)
        c1, c2 = st.columns(2)
        did = c1.number_input("ID", min_value=0, step=1)
        new_pred = c2.selectbox("Prediction", ["SPAM", "NOT SPAM"])
        b1, b2, b3 = st.columns(3)
        if b1.button("✏️ " + T["update"]):
            db.update_detection(int(did), new_pred)
            st.success("OK")
        if b2.button("🗑️ " + T["delete"]):
            db.delete_detection(int(did))
            st.rerun()
        b3.download_button("⬇️ " + T["download_csv"], hist.to_csv(index=False).encode(),
                           "email_history.csv", "text/csv")

elif page == "lists":
    st.title("⛔ " + T["lists"])
    t1, t2 = st.tabs(["⛔ Blacklist", "✅ Whitelist"])
    with t1:
        item = st.text_input(T["sender_email"], key="bl")
        if st.button("Add to Blacklist"):
            if item and db.add_list("blacklist", user["id"], item, "sender"):
                st.rerun()
            else:
                st.warning("Already exists / empty")
        st.dataframe(blacklist_df, use_container_width=True)
        if len(blacklist_df):
            rid = st.number_input("ID", min_value=0, step=1, key="blr")
            if st.button("Remove from Blacklist"):
                db.remove_list("blacklist", int(rid))
                st.rerun()
    with t2:
        item2 = st.text_input(T["sender_email"], key="wl")
        if st.button("Add to Whitelist"):
            if item2 and db.add_list("whitelist", user["id"], item2, "sender"):
                st.rerun()
            else:
                st.warning("Already exists / empty")
        st.dataframe(whitelist_df, use_container_width=True)
        if len(whitelist_df):
            rid2 = st.number_input("ID", min_value=0, step=1, key="wlr")
            if st.button("Remove from Whitelist"):
                db.remove_list("whitelist", int(rid2))
                st.rerun()

elif page == "reports":
    st.title("📄 " + T["reports"])
    hist = db.get_history(user["id"])
    if len(hist) == 0:
        st.info(T["no_records"])
    else:
        st.dataframe(hist, use_container_width=True)
        st.download_button("⬇️ " + T["download_csv"], hist.to_csv(index=False).encode(),
                           "spam_report.csv", "text/csv")
        pdf_buf = make_pdf_report(hist, user["username"])
        if pdf_buf:
            st.download_button("⬇️ " + T["download_pdf"], pdf_buf, "spam_report.pdf", "application/pdf")
        else:
            st.warning("py -m pip install reportlab")

elif page == "chat":
    st.title("🤖 " + T["chat"])
    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
    if q := st.chat_input(T["chat_ph"]):
        st.session_state.chat.append({"role": "user", "content": q})
        st.session_state.chat.append({"role": "assistant", "content": chatbot_reply(q)})
        st.rerun()

elif page == "admin":
    st.title("🛠️ " + T["admin"])
    tabs = st.tabs([T["users"], T["model_perf"], T["all_det"]])
    with tabs[0]:
        users_df = db.get_all_users()
        st.dataframe(users_df, use_container_width=True)
        st.metric(T["total_users"], len(users_df))
    with tabs[1]:
        comp = pd.DataFrame(data["comparison"]).T
        st.dataframe(comp, use_container_width=True)
        st.bar_chart(comp[["accuracy", "precision", "recall", "f1"]])
    with tabs[2]:
        all_det = db.pd_read("SELECT * FROM detections ORDER BY id DESC")
        st.dataframe(all_det, use_container_width=True)

st.markdown("---")
st.caption("Advanced Major Project | AI-Based Spam Email Alert System")