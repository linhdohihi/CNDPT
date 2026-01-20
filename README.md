# Google Trends Analysis - AI Chatbots

Phân tích xu hướng Google Trends cho 4 AI Chatbots: ChatGPT, Claude, Gemini, Deepseek

## 📁 Cấu trúc Project

```
src/
├── config/              # Cấu hình
│   └── settings.py      # Constants, file paths, thresholds
├── utils/               # Utilities
│   ├── data_loader.py   # Load CSV files
│   └── trend_analyzer.py # Linear Regression, MA, CMGR, Momentum
├── visualization/       # Charts
│   └── chart_generator.py # Matplotlib charts
├── data/                # Dữ liệu CSV
│   ├── Compare_WW.csv   # So sánh tuyệt đối (cùng scale)
│   ├── ChatGPT_WW.csv   # File riêng ChatGPT
│   ├── Claude_WW.csv    # File riêng Claude
│   ├── Gemini_WW.csv    # File riêng Gemini
│   └── Deepseek_WW.csv  # File riêng Deepseek
├── output/              # Kết quả phân tích
│   ├── 01_comparison_chart.png
│   ├── 02_average_ranking.png
│   ├── 03_rolling_average.png
│   ├── 04_correlation_heatmap.png
│   └── bao_cao_phan_tich.txt
├── main.py              # Script phân tích chính
├── dashboard.py         # Streamlit dashboard
└── requirements.txt     # Dependencies
```

## 🚀 Cài đặt

### Bước 1: Tạo Virtual Environment (Khuyến nghị)

```bash
# Windows PowerShell
cd src
python -m venv .venv
.venv\Scripts\Activate.ps1

# Windows CMD
python -m venv .venv
.venv\Scripts\activate.bat

# Linux/Mac
python -m venv .venv
source .venv/bin/activate
```

### Bước 2: Cài đặt Dependencies

```bash
# Sau khi activate venv
pip install -r requirements.txt
```

**Lưu ý:**
- Virtual environment giúp cô lập dependencies
- Luôn activate venv trước khi chạy code
- Để thoát venv: `deactivate`

## 📊 Sử dụng

### 1. Chạy phân tích batch (tạo charts + báo cáo)

```bash
python main.py
```

**Output:**
- 4 biểu đồ PNG (300 DPI) trong `output/`
- Báo cáo chi tiết `output/bao_cao_phan_tich.txt`

### 2. Chạy dashboard tương tác

```bash
streamlit run dashboard.py
```

**Dashboard URL:** http://localhost:8501

**Features:**
- Tab 1: So sánh mức độ quan tâm tuyệt đối (Compare_WW.csv)
- Tab 2: Phân tích sức khỏe nội tại từng keyword (file riêng)
- Tab 3: Heatmap tương quan
- Tab 4: Dữ liệu thô + download CSV

## 🎯 Logic Phân tích

### 1. So sánh Tuyệt đối (Compare_WW.csv)
- **Mục đích**: So sánh mức độ quan tâm TƯƠNG ĐỐI giữa các keyword
- **Ví dụ**: Deepseek đạt 28 = 28% mức độ quan tâm của ChatGPT (44)
- **Dùng cho**: Biểu đồ 1, 2, Tab 1 của dashboard

### 2. Phân tích Nội tại (File riêng lẻ)
- **Mục đích**: Đánh giá SỨC KHỎE NỘI TẠI của từng keyword
- **Dữ liệu**: Mỗi file chuẩn hóa độc lập (100 = đỉnh của riêng nó)
- **Phương pháp**:
  - **Linear Regression**: Xu hướng tổng thể (slope, R²)
  - **Moving Average**: So sánh giá trị hiện tại với MA12
  - **CMGR**: Compound Monthly Growth Rate
  - **Momentum**: Thay đổi 4 tuần gần nhất
- **Dùng cho**: Phân tích xu hướng, Tab 2 của dashboard

## 📈 Kết quả Phân tích

### Xếp hạng Mức độ Quan tâm (từ Compare_WW.csv)
1. **ChatGPT**: 36.59 (trung bình)
2. **Gemini**: 8.42
3. **Claude**: 1.82
4. **Deepseek**: 1.35

### Xu hướng Nội tại
- **ChatGPT**: TĂNG MẠNH (slope=0.530, R²=0.839) - đang chậm lại
- **Claude**: TĂNG NHẸ (slope=0.486, R²=0.825) - ổn định
- **Gemini**: TĂNG NHẸ (slope=0.311, R²=0.465) - tăng tốc
- **Deepseek**: GIẢM NHẸ (slope=-0.254, R²=0.101) - không ổn định

## 🔧 Cấu hình

Chỉnh sửa `config/settings.py`:

```python
# Thay đổi ngưỡng phân loại xu hướng
SLOPE_STRONG_INCREASE = 0.5
SLOPE_MODERATE_INCREASE = 0.2

# Cửa sổ Rolling Average
ROLLING_WINDOW_DEFAULT = 12
MA_WINDOW = 12

# Độ tin cậy R²
R_SQUARED_THRESHOLD = 0.7
```

## 📦 Dependencies

- `pandas>=2.0.0` - Data processing
- `matplotlib>=3.7.0` - Static charts
- `numpy>=1.24.0` - Numerical operations
- `scipy>=1.10.0` - Linear regression
- `streamlit>=1.28.0` - Interactive dashboard
- `plotly>=5.18.0` - Interactive charts
- `pyarrow>=14.0.0` - Fast CSV parsing

## 📝 Files Chính

### main.py
Script batch analysis tạo tất cả charts và báo cáo.

**Workflow:**
1. Load Compare_WW.csv và files riêng
2. Tạo 4 biểu đồ (comparison, ranking, rolling avg, heatmap)
3. Phân tích xu hướng (Linear Regression, MA, CMGR, Momentum)
4. Ghi báo cáo text với đầy đủ metrics

### dashboard.py
Streamlit interactive dashboard với 4 tabs.

**Features:**
- Sidebar filters (keywords, date range, rolling average)
- Tab 1: So sánh tuyệt đối với Compare_WW.csv
- Tab 2: Phân tích chi tiết từng keyword với metrics chuyên nghiệp
- Tab 3: Correlation heatmap
- Tab 4: Raw data viewer + CSV download

### config/settings.py
Centralized configuration cho toàn bộ project.

### utils/data_loader.py
Functions load và parse Google Trends CSV:
- `load_compare_data()` - Load Compare_WW.csv
- `load_single_keyword_data()` - Load file riêng lẻ
- `load_all_data()` - Merge tất cả file riêng

### utils/trend_analyzer.py
Professional trend analysis methods:
- `calculate_linear_regression()` - Slope, R², p-value
- `calculate_ma_trend()` - So sánh với Moving Average
- `calculate_compound_growth_rate()` - CMGR
- `calculate_recent_momentum()` - 4-week momentum
- `calculate_trend_metrics()` - Tổng hợp tất cả metrics

### visualization/chart_generator.py
Matplotlib chart generation:
- `create_comparison_chart()` - Line chart so sánh
- `create_ranking_chart()` - Bar chart xếp hạng
- `create_rolling_average_chart()` - Xu hướng với MA
- `create_correlation_heatmap()` - Heatmap tương quan

## 🎨 Customization

### Thay đổi màu sắc
Edit `config/settings.py`:
```python
CHART_COLORS = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']
```

### Thêm keyword mới
1. Export CSV từ Google Trends
2. Đặt file vào `data/`
3. Thêm vào `config/settings.py`:
```python
FILES_MAP = {
    'ChatGPT': 'data/ChatGPT_WW.csv',
    'NewKeyword': 'data/NewKeyword_WW.csv'  # Thêm dòng này
}
```

## 📊 Data Format

Google Trends CSV format:
```csv
Category: All categories

Week,Keyword: (Worldwide)
2024-01-01,45
2024-01-08,<1
2024-01-15,52
```

**Notes:**
- Skip 2 dòng đầu (header ở line 3)
- "<1" được convert thành 0
- Week format: YYYY-MM-DD

## 🐛 Troubleshooting

### Error: "Khong doc duoc file"
- Kiểm tra file CSV trong `data/` folder
- Đảm bảo format CSV đúng (skip 2 rows)

### Dashboard không load
```bash
# Kiểm tra Streamlit đang chạy
Get-Process | Where-Object {$_.ProcessName -like "*streamlit*"}

# Restart dashboard
streamlit run dashboard.py
```

### Biểu đồ không hiển thị tiếng Việt
Font mặc định: DejaVu Sans (hỗ trợ Unicode)
Thay đổi trong `config/settings.py`:
```python
MPL_FONT = 'DejaVu Sans'  # hoặc 'Arial Unicode MS'
```

## 📄 License

Project phân tích học thuật - Đề tài 4.1

## 👥 Author

Google Trends Analysis Project
