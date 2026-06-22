# admin_dashboard.py
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from ultralytics import YOLO

from components.flywheel import render_flywheel_tab
from components.languages import render_languages_tab
from database import get_mysql_connection

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / os.getenv("MODEL_PATH", "models/best.pt")

st.set_page_config(page_title="生態園區管理員智慧中台", layout="wide")

# PoC 展示用帳密。正式產品化時，請改為資料庫帳號、Bcrypt 密碼雜湊、JWT/OAuth2 與操作紀錄。
ADMIN_CREDENTIALS = {
    "admin": {"password": "password123", "role": "super_admin", "title": "總超級管理員"},
    "kevin_ai": {"password": "kevin_test_pass", "role": "data_labeler", "title": "AI 數據標籤同仁"},
    "yuki_tour": {"password": "yuki_test_pass", "role": "translator", "title": "園區外語翻譯官"},
}

for key, default in {
    "authenticated": False,
    "current_user": None,
    "user_role": None,
    "user_title": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

if not st.session_state["authenticated"]:
    st.title("🔒 園區智慧中台 - 安全身分驗證")
    st.caption("本系統涉及生態數據歸檔與 3NF 多國語言資料維護，請輸入管理員憑證登入。")

    col_l1, col_l2, col_l3 = st.columns([1, 1.2, 1])
    with col_l2:
        with st.form(key="backstage_login_form", clear_on_submit=False):
            st.subheader("管理員登入")
            input_user = st.text_input("請輸入管理員帳號：").strip()
            input_pass = st.text_input("請輸入管理員密碼：", type="password")
            submit_login = st.form_submit_button("🔑 驗證並進入中台", type="primary")

            if submit_login:
                account = ADMIN_CREDENTIALS.get(input_user)
                if account and account["password"] == input_pass:
                    st.session_state["authenticated"] = True
                    st.session_state["current_user"] = input_user
                    st.session_state["user_role"] = account["role"]
                    st.session_state["user_title"] = account["title"]
                    st.toast(f"🎉 驗證成功！歡迎【{account['title']}】回到智慧中台。")
                    st.rerun()
                else:
                    st.error("❌ 帳號或密碼有誤，請重新輸入。")
    st.stop()

col_title, col_logout = st.columns([7, 2])
with col_title:
    st.title("🦁 生態園區智慧導覽 - 視覺化智慧管理後台")
with col_logout:
    st.write("")
    st.write(f"🟢 線上：`{st.session_state['current_user']}` ({st.session_state['user_title']})")
    if st.button("🚪 登出系統", type="secondary", use_container_width=True):
        st.session_state["authenticated"] = False
        st.session_state["current_user"] = None
        st.session_state["user_role"] = None
        st.session_state["user_title"] = None
        st.rerun()


@st.cache_resource
def load_yolo_model():
    if MODEL_PATH.exists():
        return YOLO(str(MODEL_PATH))
    return None


model = load_yolo_model()
if model is None:
    st.warning(f"⚠️ 找不到 AI 模型檔案：{MODEL_PATH}。飛輪自動綠色通道功能將受限，但人工審核仍可使用。")

current_role = st.session_state["user_role"]

if current_role == "super_admin":
    tab1, tab2 = st.tabs(["🔄 智慧資料飛輪 (AI 雙重審核)", "🌐 多國語言與物種管理"])
    with tab1:
        render_flywheel_tab(model, get_mysql_connection)
    with tab2:
        render_languages_tab(get_mysql_connection)
elif current_role == "data_labeler":
    st.info("💡 您的帳號權限為【AI 數據標籤】，系統已自動媒合對應工作面板。")
    tab1 = st.tabs(["🔄 智慧資料飛輪 (AI 雙重審核)"])[0]
    with tab1:
        render_flywheel_tab(model, get_mysql_connection)
elif current_role == "translator":
    st.info("💡 您的帳號權限為【多國語言維護】，系統已自動媒合對應工作面板。")
    tab2 = st.tabs(["🌐 多國語言與物種管理"])[0]
    with tab2:
        render_languages_tab(get_mysql_connection)
else:
    st.error("無效的使用者角色，請重新登入。")
