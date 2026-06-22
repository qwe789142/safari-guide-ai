# 多國語言與查詢模組

# components/languages.py
import streamlit as st
import pandas as pd
import pymysql

def fetch_all_species_main(get_mysql_connection):
    conn = get_mysql_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    try:
        cursor.execute("SELECT id, eng_name, scientific_name FROM animal_main")
        return cursor.fetchall()
    except Exception as e:
        st.error(f"撈取物種主表失敗: {e}")
        return []
    finally:
        cursor.close()
        conn.close()

def fetch_all_translations_view(get_mysql_connection):
    conn = get_mysql_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    sql = """
        SELECT m.eng_name AS '物種英文名', t.language_code AS '語言代碼', 
               t.display_name AS '生物顯示名稱', t.description AS '生態導覽介紹文案'
        FROM animal_translation t
        JOIN animal_main m ON t.animal_id = m.id
        ORDER BY m.eng_name ASC, t.language_code ASC
    """
    try:
        cursor.execute(sql)
        return cursor.fetchall()
    except Exception as e:
        return []
    finally:
        cursor.close()
        conn.close()

def insert_new_translation(animal_id, lang_code, display_name, description, get_mysql_connection):
    conn = get_mysql_connection()
    cursor = conn.cursor()
    sql = """
        INSERT INTO animal_translation (animal_id, language_code, display_name, description)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE display_name = %s, description = %s
    """
    try:
        cursor.execute(sql, (animal_id, lang_code, display_name, description, display_name, description))
        conn.commit()
        return True
    except Exception as e:
        st.error(f"SQL 寫入失敗: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

def render_languages_tab(get_mysql_connection):
    st.header("🌐 多國語言導覽內容動態擴充")
    st.info("管理員可以在此處直接為現有物種新增不同的語系（如日文、韓文），前端切換時即可即時顯示！")

    # ─── 🚀 1. 新增與發布表單區 ───
    st.subheader("🚀 儲存或覆蓋全新語言介紹")
    species_list = fetch_all_species_main(get_mysql_connection)
    
    if not species_list:
        st.warning("⚠️ 目前資料庫主表（animal_main）內沒有任何生物資料，請先確認執行過 init_mysql.py！")
        return

    species_options = {f"{s['eng_name']} ({s['scientific_name']})": s['id'] for s in species_list}
    selected_species_name = st.selectbox("1. 請選擇要擴充語言的物種：", list(species_options.keys()))
    animal_id = species_options[selected_species_name]
    
    # 為了避免 widget 被清空時引發的 StreamlitAPIException，我們直接用 st.form 內部狀態處理
    with st.form(key="multi_lang_form", clear_on_submit=True):
        col_lang, col_name = st.columns(2)
        with col_lang:
            lang_code = st.text_input("2. 輸入語言代碼 (例如: ja 代表日文, ko 代表韓文):", value="ja")
        with col_name:
            display_name = st.text_input("3. 輸入該語言的生物顯示名稱 (例如: 蝶):")
            
        description = st.text_area("4. 輸入該語言的生態導覽介紹文案：")
        submit_button = st.form_submit_button("🚀 儲存並發布新語言介紹", type="primary")

        if submit_button:
            t_lang = lang_code.strip()
            t_name = display_name.strip()
            t_desc = description.strip()
            
            if t_lang and t_name and t_desc:
                success = insert_new_translation(
                    animal_id=animal_id,
                    lang_code=t_lang.lower(),
                    display_name=t_name,
                    description=t_desc,
                    get_mysql_connection=get_mysql_connection
                )
                if success:
                    st.success(f"🎉 成功！已成功將物種 ID {animal_id} 的【{t_lang}】語系內容寫入 3NF 資料表！")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("❌ 寫入資料庫失敗，請檢查欄位格式。")
            else:
                st.warning("⚠️ 所有欄位（語言代碼、生物名稱、導覽介紹）皆為必填，請檢查是否有遺漏！")
    
    # ─── 🔍 2. 現有語言導覽即時查詢區 ───
    st.subheader("🔍 現有語言介紹動態查詢")
    translations_data = fetch_all_translations_view(get_mysql_connection)
    
    if translations_data:
        df_trans = pd.DataFrame(translations_data)
        col_search1, col_search2 = st.columns(2)
        with col_search1:
            species_list_search = ["✨ 全部物種 (All)"] + list(df_trans["物種英文名"].unique())
            search_species = st.selectbox("👉 選擇查詢物種：", species_list_search, key="query_species_select")
        with col_search2:
            lang_list_search = ["✨ 全部語言 (All)"] + list(df_trans["語言代碼"].unique())
            search_lang = st.selectbox("👉 選擇查詢語言：", lang_list_search, key="query_lang_select")
            
        filtered_df = df_trans.copy()
        if search_species != "✨ 全部物種 (All)":
            filtered_df = filtered_df[filtered_df["物種英文名"] == search_species]
        if search_lang != "✨ 全部語言 (All)":
            filtered_df = filtered_df[filtered_df["語言代碼"] == search_lang]
            
        st.dataframe(filtered_df, use_container_width=True, hide_index=True)
        st.caption(f"📊 提示：目前共有 {len(filtered_df)} 筆導覽文案符合您的篩選條件。")
    else:
        st.caption("ℹ️ 目前資料庫中尚未建立任何多國語言對應紀錄。")
        
    st.markdown("<hr style='border: 0; border-top: 1px dashed #444; margin: 25px 0;'>", unsafe_allow_html=True)
    
    