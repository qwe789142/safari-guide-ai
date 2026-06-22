# 智慧飛輪審核模組
# components/flywheel.py

import streamlit as st
import os
import shutil
import pymysql
from dotenv import load_dotenv
from utils import normalize_model_class

load_dotenv()
SRC_DIR = os.getenv("UPLOAD_DIR", "visitor_uploads")
VERIFIED_DIR = os.getenv("VERIFIED_DIR", "verified_dataset")
AUTO_APPROVAL_CONFIDENCE = float(os.getenv("AUTO_APPROVAL_CONFIDENCE", "0.99"))

def render_flywheel_tab(model, get_mysql_connection):
    st.header("遊客辨識數據智慧審核中台")
    st.caption(f"結合系統內部 YOLO 模型進行第二次審核：信心度 ≥ {AUTO_APPROVAL_CONFIDENCE:.0%} 且一致者走自動綠色通道；其餘進入人工視覺化審核。")
    
    # ─── 🔄 核心自動化步驟 ───
    conn = get_mysql_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    try:
        cursor.execute("SELECT * FROM feedback_photos WHERE is_approved = 0")
        all_pending = cursor.fetchall()
    except Exception as e:
        st.error(f"無法撈取審核資料: {e}")
        all_pending = []
    finally:
        cursor.close()
        conn.close()

    if all_pending and model is not None:
        auto_processed_count = 0
        conn = get_mysql_connection()
        cursor = conn.cursor()
        
        for record in all_pending:
            record_id = record['id']
            file_path = record['file_path']
            tourist_label = record['user_confirmed_class']
            
            filename = os.path.basename(file_path)
            actual_src_path = os.path.join(SRC_DIR, filename)
            
            if not os.path.exists(actual_src_path):
                cursor.execute("UPDATE feedback_photos SET is_approved = -1 WHERE id = %s", (record_id,))
                conn.commit()
                auto_processed_count += 1
                continue
            
            results = model(actual_src_path, verbose=False)
            result = results[0]
            
            if getattr(result, 'probs', None) is not None and result.probs.top1conf is not None:
                ai_confidence = float(result.probs.top1conf.item())
                top1_idx = int(result.probs.top1)
                ai_predicted_class = normalize_model_class(result.names[top1_idx])
            else:
                ai_confidence = 0.0
                ai_predicted_class = "unknown"
                
            if ai_predicted_class == tourist_label and ai_confidence >= AUTO_APPROVAL_CONFIDENCE:
                target_species_dir = os.path.join(VERIFIED_DIR, tourist_label)
                os.makedirs(target_species_dir, exist_ok=True)
                dest_path = os.path.join(target_species_dir, filename)
                
                shutil.move(actual_src_path, dest_path)
                
                base_name = os.path.splitext(filename)[0]
                label_path = os.path.join(target_species_dir, f"{base_name}.txt")
                if tourist_label == "other":
                    with open(label_path, "w", encoding="utf-8") as f: pass
                else:
                    with open(label_path, "w", encoding="utf-8") as f: f.write(f"# class: {tourist_label}\n")
                
                cursor.execute("UPDATE feedback_photos SET is_approved = 1, file_path = %s WHERE id = %s", (dest_path, record_id))
                conn.commit()
                auto_processed_count += 1
                
        cursor.close()
        conn.close()
        
        if auto_processed_count > 0:
            st.toast(f"⚡ 飛輪自動化：已有 {auto_processed_count} 筆高品質數據通過綠色通道自動歸檔！")
            st.rerun()

    # ─── 👤 人工審核畫面 ───
    conn = get_mysql_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT * FROM feedback_photos WHERE is_approved = 0 ORDER BY id DESC")
    remaining_feedbacks = cursor.fetchall()
    cursor.close()
    conn.close()

    if not remaining_feedbacks:
        st.success("🎉 目前沒有需要人工審核的照片，資料飛輪狀態完美！")
    else:
        st.warning(f"📋 共有 {len(remaining_feedbacks)} 筆照片未達自動門檻，需人工判定：")
        
        for fb in remaining_feedbacks:
            with st.container(border=True):
                col1, col2, col3 = st.columns([1.5, 2.5, 2])
                filename = os.path.basename(fb['file_path'])
                actual_src_path = os.path.join(SRC_DIR, filename)
                
                with col1:
                    if os.path.exists(actual_src_path):
                        st.image(actual_src_path, caption=f"暫存路徑: {actual_src_path}", use_container_width=True)
                    else:
                        st.error("⚠️ 找不到實體照片檔案")
                
                with col2:
                    st.markdown(f"**流水號 (ID):** `{fb['id']}`")
                    st.markdown(f"**AI 當時預測:** :orange[{fb['predicted_class']}]")
                    user_label = fb['user_confirmed_class']
                    if user_label == "other":
                        st.markdown(f"**遊客修正標籤:** :red[其他 / Other (環境雜訊)]")
                    else:
                        st.markdown(f"**遊客修正標籤:** :green[{user_label}]")
                
                with col3:
                    st.write("")
                    if st.button(f"✅ 核准歸檔 (ID: {fb['id']})", key=f"app_{fb['id']}", type="primary"):
                        if os.path.exists(actual_src_path):
                            target_species_dir = os.path.join(VERIFIED_DIR, user_label)
                            os.makedirs(target_species_dir, exist_ok=True)
                            dest_path = os.path.join(target_species_dir, filename)
                            shutil.move(actual_src_path, dest_path)
                            
                            base_name = os.path.splitext(filename)[0]
                            label_path = os.path.join(target_species_dir, f"{base_name}.txt")
                            if user_label == "other":
                                with open(label_path, "w", encoding="utf-8") as f: pass
                            else:
                                with open(label_path, "w", encoding="utf-8") as f: f.write(f"# class: {user_label}\n")
                            
                            conn = get_mysql_connection()
                            cursor = conn.cursor()
                            cursor.execute("UPDATE feedback_photos SET is_approved = 1, file_path = %s WHERE id = %s", (dest_path, fb['id']))
                            conn.commit()
                            cursor.close()
                            conn.close()
                            st.rerun()
                    
                    if st.button(f"❌ 淘汰刪除 (ID: {fb['id']})", key=f"del_{fb['id']}", type="secondary"):
                        if os.path.exists(actual_src_path):
                            os.remove(actual_src_path)
                        conn = get_mysql_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE feedback_photos SET is_approved = -1 WHERE id = %s", (fb['id'],))
                        conn.commit()
                        cursor.close()
                        conn.close()
                        st.rerun()