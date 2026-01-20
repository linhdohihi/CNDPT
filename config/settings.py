"""
Cấu hình dự án Google Trends Analysis
"""
import os

# Đường dẫn dữ liệu
DATA_DIR = 'data'
DATA_VN_DIR = 'datavn'
OUTPUT_DIR = 'output'

# ====== DỮ LIỆU TOÀN CẦU (Worldwide) ======
COMPARE_FILE = os.path.join(DATA_DIR, 'Compare_WW.csv')

FILES_MAP = {
    'ChatGPT': os.path.join(DATA_DIR, 'ChatGPT_WW.csv'),
    'Claude': os.path.join(DATA_DIR, 'Claude_WW.csv'),
    'Gemini': os.path.join(DATA_DIR, 'Gemini_WW.csv'),
    'Deepseek': os.path.join(DATA_DIR, 'Deepseek_WW.csv')
}

# ====== DỮ LIỆU VIỆT NAM ======
COMPARE_FILE_VN = os.path.join(DATA_VN_DIR, 'multiTimeline_Compare_VN.csv')

FILES_MAP_VN = {
    'ChatGPT': os.path.join(DATA_VN_DIR, 'multiTimeline_Chatgpt_VN.csv'),
    'Claude': os.path.join(DATA_VN_DIR, 'multiTimeline_Claude_VN.csv'),
    'Gemini': os.path.join(DATA_VN_DIR, 'multiTimeline_Gemini_VN.csv'),
    'Deepseek': os.path.join(DATA_VN_DIR, 'multiTimeline_DeepSeek_VN.csv')
}

# Cấu hình phân tích
ROLLING_WINDOW_DEFAULT = 12
MA_WINDOW = 12

# Ngưỡng phân loại xu hướng
SLOPE_STRONG_INCREASE = 0.5
SLOPE_MODERATE_INCREASE = 0.2
SLOPE_MODERATE_DECREASE = -0.2
SLOPE_STRONG_DECREASE = -0.5

R_SQUARED_THRESHOLD = 0.7  # Độ tin cậy cao

# Màu sắc cho biểu đồ
CHART_COLORS = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']

# Cấu hình matplotlib
MPL_FONT = 'DejaVu Sans'
MPL_DPI = 300
MPL_FIGSIZE_LARGE = (16, 8)
MPL_FIGSIZE_MEDIUM = (12, 7)

# Tạo thư mục output nếu chưa có
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)
