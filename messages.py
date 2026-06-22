# messages.py

# 定義後端所有回傳訊息的語系字典
SYSTEM_MESSAGES = {
    "zh": {
        "recognition_failed": "無法辨識：此畫面不符合資料庫中任何生物特徵。",
        "species_not_found": "此生物尚未載入系統資料庫，或畫面特徵不夠清晰。",
        "no_description": "辨識成功，但資料庫中尚無此物種的對應文字介紹。",
        "model_not_loaded": "系統核心模型未成功載入。",
        "file_not_found": "找不到該圖片檔案。",
        "feedback_thanks": "感謝您的回報！您的照片已提交至生態審核庫。",
        "invalid_file_type": "僅支援 JPG、JPEG、PNG、WEBP 圖片格式。",
        "file_too_large": "圖片檔案過大，請壓縮後再上傳。"
    },
    "en": {
        "recognition_failed": "Recognition Failed: Feature undetected.",
        "species_not_found": "This species is not yet available in the database, or the image is too blurry.",
        "no_description": "Identified successfully, but no matching description found in the database.",
        "model_not_loaded": "System core model not loaded.",
        "file_not_found": "File not found.",
        "feedback_thanks": "Thank you for your feedback! Your photo has been submitted to the staging library.",
        "invalid_file_type": "Only JPG, JPEG, PNG, and WEBP image formats are supported.",
        "file_too_large": "The image is too large. Please compress it and try again."
    },
    "ja": {
        "recognition_failed": "識別できませんでした：この画像はデータベース内のどの生物の特徴とも一致しません。",
        "species_not_found": "この生物はまだシステムデータベースに登録されていないか、画像が不鮮明です。",
        "no_description": "識別には成功しましたが、データベースにこの物種に対応する説明文がまだありません。",
        "model_not_loaded": "システムコアモデルが正常に読み込まれていません。",
        "file_not_found": "該当する画像ファイルが見つかりません。",
        "feedback_thanks": "フィードバックありがとうございます！お写真は生態審査ライブラリに送信されました。",
        "invalid_file_type": "JPG、JPEG、PNG、WEBP の画像形式のみ対応しています。",
        "file_too_large": "画像ファイルが大きすぎます。圧縮してから再度アップロードしてください。"
    }
}
# 💡 未來如果要對接其他語言，直接在這裡橫向擴充即可，完全不需要改動 main.py 的邏輯！


def get_msg(key: str, lang: str = "zh") -> str:
    """
    安全獲取對應語系訊息的防呆工具函式
    如果前端傳入不支援的語系，會自動降級（Fallback）使用英文 'en'
    """
    lang_dict = SYSTEM_MESSAGES.get(lang, SYSTEM_MESSAGES["en"])
    return lang_dict.get(key, lang_dict.get(key, "Unknown system status"))