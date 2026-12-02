import glob
import os
import re
import xml.etree.ElementTree as ET
from datetime import date, datetime, time, timedelta
from urllib.parse import unquote

import pandas as pd
import requests
import streamlit as st

# ==========================================================
# 1. 여기에 공공데이터포털 일반 인증키(Decoding)를 붙여넣으세요
#    (배포 시에는 GitHub 대신 Streamlit Cloud Secrets의 PUBLIC_DATA_KEY 권장)
# ==========================================================
DEFAULT_API_KEY = ""


def get_configured_api_key() -> str:
    try:
        secret_val = st.secrets.get("PUBLIC_DATA_KEY", "")
        if secret_val and str(secret_val).strip():
            return str(secret_val).strip()
    except Exception:
        pass
    return DEFAULT_API_KEY.strip()


st.set_page_config(
    page_title="야기야기 | 스마트 복약·유통기한·DUR 관리",
    page_icon="💊",
    layout="centered",
)

# ==========================================================
# 2. 모바일 앱 스타일 커스텀 CSS (야기야기 민트-블루 테마)
# ==========================================================
st.markdown(
    """
    <style>
    .block-container {
        max-width: 560px !important;
        padding-top: 2.6rem !important;
        padding-bottom: 4rem !important;
    }
    div[data-testid="stRadio"] > div {
        padding-top: 4px !important;
        padding-bottom: 4px !important;
        overflow: visible !important;
    }
    div[data-testid="stRadio"] label {
        line-height: 1.4 !important;
        white-space: nowrap !important;
    }
    .yagiyagi-brand {
        color: #4EA898;
        font-weight: 800;
        font-size: 0.95rem;
        margin-bottom: 0.1rem;
    }
    .yagiyagi-title {
        color: #111827;
        font-weight: 800;
        font-size: 1.75rem;
        margin-top: 0;
        margin-bottom: 1.1rem;
    }
    .hero-card {
        background: linear-gradient(135deg, #52A896 0%, #5B89C7 100%);
        border-radius: 20px;
        padding: 1.4rem 1.5rem;
        color: #FFFFFF;
        box-shadow: 0 10px 24px rgba(82, 168, 150, 0.22);
        margin-bottom: 1.2rem;
    }
    .hero-grid {
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .hero-col { width: 48%; }
    .hero-divider {
        width: 1px;
        height: 54px;
        background: rgba(255, 255, 255, 0.35);
    }
    .hero-label { font-size: 0.85rem; opacity: 0.92; margin-bottom: 0.25rem; }
    .hero-num { font-size: 2rem; font-weight: 800; line-height: 1.1; }
    .hero-num span { font-size: 1rem; font-weight: 600; margin-left: 2px; }
    .hero-sub { margin-top: 0.9rem; font-size: 0.78rem; opacity: 0.88; }
    .empty-card {
        background: #FFFFFF;
        border: 1px solid #EEF2F6;
        border-radius: 20px;
        padding: 2.6rem 1.5rem 2.2rem 1.5rem;
        text-align: center;
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.04);
        margin-bottom: 1rem;
    }
    .mint-guide-box {
        background: #E7F4F1;
        border-radius: 14px;
        padding: 0.95rem 1.1rem;
        color: #1F2937;
        font-size: 0.9rem;
        line-height
