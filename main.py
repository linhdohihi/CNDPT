"""
Google Trends Analysis - Main Script
Phân tích xu hướng Google Trends cho 4 AI Chatbots
"""
import warnings
warnings.filterwarnings('ignore')

from config.settings import (
    COMPARE_FILE, FILES_MAP, OUTPUT_DIR,
    ROLLING_WINDOW_DEFAULT
)
from utils import (
    load_compare_data, load_all_data,
    calculate_trend_metrics
)
from visualization import (
    create_comparison_chart, create_ranking_chart,
    create_rolling_average_chart, create_correlation_heatmap
)


def generate_report(df_compare, df_total, report_path):
    """Tạo báo cáo phân tích text"""
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("="*60 + "\n")
        f.write("BAO CAO PHAN TICH HANH VI NGUOI DUNG\n")
        f.write("TU DU LIEU GOOGLE TRENDS\n")
        f.write("="*60 + "\n\n")
        
        # Giải thích logic
        f.write("CHU Y: LOGIC PHAN TICH\n")
        f.write("-" * 60 + "\n")
        f.write("1. BIEU DO SO SANH (Chart 1 & 2):\n")
        f.write("   - Su dung: Compare_WW.csv\n")
        f.write("   - Muc dich: So sanh MUC DO QUAN TAM TUONG DOI giua cac keyword\n")
        f.write("   - Vi du: Deepseek dat 28 = 28% muc do quan tam cua ChatGPT (44)\n")
        f.write("   - Y nghia: The hien thi phan tuyet doi cua tung keyword\n\n")
        f.write("2. PHAN TICH XU HUONG (Trend Analysis):\n")
        f.write("   - Su dung: File rieng le (ChatGPT_WW.csv, Claude_WW.csv, etc.)\n")
        f.write("   - Muc dich: Phan tich SUC KHOE NOI TAI cua tung keyword\n")
        f.write("   - Moi file chuan hoa doc lap (100 = dinh cao cua rieng no)\n")
        f.write("   - Y nghia: Danh gia xu huong tang/giam cua chinh keyword do theo thoi gian\n")
        f.write("   - Phuong phap: Linear Regression, Moving Average, CMGR, Momentum\n\n")
        f.write("="*60 + "\n\n")
        
        # Thông tin cơ bản
        f.write("1. THONG TIN CO BAN\n")
        f.write("-" * 60 + "\n")
        f.write(f"Khoang thoi gian: {df_total.index.min().strftime('%Y-%m-%d')} den {df_total.index.max().strftime('%Y-%m-%d')}\n")
        f.write(f"Tong so tuan: {len(df_total)}\n")
        f.write(f"Cac tu khoa: {', '.join(df_total.columns)}\n\n")
        
        # Ranking từ Compare_WW
        f.write("2. XEP HANG MUC DO QUAN TAM TUONG DOI (Tu Compare_WW.csv)\n")
        f.write("-" * 60 + "\n")
        compare_avg = df_compare.mean().sort_values(ascending=False)
        for rank, (keyword, avg_val) in enumerate(compare_avg.items(), 1):
            f.write(f"{rank}. {keyword}: {avg_val:.2f} (trung binh)\n")
        
        f.write(f"\nMuc do quan tam tuan gan nhat ({df_compare.index[-1].strftime('%Y-%m-%d')}):\n")
        last_week = df_compare.iloc[-1].sort_values(ascending=False)
        for keyword, val in last_week.items():
            f.write(f"  - {keyword}: {val:.0f}\n")
        f.write("\n")
        
        # Peak time
        f.write("3. THOI DIEM DAT DINH - NOI TAI (Tu file rieng le)\n")
        f.write("-" * 60 + "\n")
        for col in df_total.columns:
            max_val = df_total[col].max()
            max_date = df_total[col].idxmax().strftime('%Y-%m-%d')
            f.write(f"- {col}: Dat dinh {max_val} vao ngay {max_date}\n")
        
        # Xu hướng
        f.write("\n4. XU HUONG DAI HAN - PHAN TICH SUC KHOE NOI TAI\n")
        f.write("-" * 60 + "\n")
        f.write("Su dung: Linear Regression Slope + Moving Average + Growth Rate\n")
        f.write("Du lieu: File rieng le (chuan hoa doc lap)\n")
        f.write("LUU Y: Chi ket luan khi R² >= 0.7 (tin cay cao)\n\n")
        
        for col in df_total.columns:
            metrics = calculate_trend_metrics(df_total[col])
            
            f.write(f"- {col}:\n")
            f.write(f"  + DO TIN CAY: R² = {metrics['r_squared']:.3f} ({metrics['reliability']})\n")
            f.write(f"  + Xu huong tong the (Slope): {metrics['slope_trend']} (slope={metrics['slope']:.3f})\n")
            f.write(f"  + Xu huong gan day (vs MA12): {metrics['ma_trend']}\n")
            f.write(f"  + Tang truong trung binh/tuan: {metrics['cmgr']:+.2f}% ({metrics['cmgr_trend']})\n")
            f.write(f"  + Gia tri: {metrics['start_value']:.1f} (dau) -> {metrics['end_value']:.1f} (cuoi) trong {metrics['num_periods']} tuan\n")
            f.write(f"  => KET LUAN: {metrics['final_trend']}\n")
            f.write("\n")
        
        # Stats
        f.write("\n5. XEP HANG THEO MUC DO QUAN TAM TRUNG BINH:\n")
        for rank, (keyword, val) in enumerate(df_total.mean().sort_values(ascending=False).items(), 1):
            f.write(f"{rank}. {keyword}: {val:.2f}\n")
        
        f.write("\n6. TRUNG BINH MUC DO QUAN TAM THEO QUY:\n")
        quarterly = df_total.resample('QE').mean()
        f.write(quarterly.to_string())
        
        f.write("\n\n7. DO BIEN DONG (STANDARD DEVIATION):\n")
        for col in df_total.columns:
            std = df_total[col].std()
            label = "Bien dong cao" if std > 20 else "Trung binh" if std > 10 else "Thap"
            f.write(f"- {col}: {std:.2f} ({label})\n")


def main():
    """Main execution"""
    print("="*60)
    print("PHAN TICH HANH VI NGUOI DUNG TU DU LIEU GOOGLE TRENDS")
    print("="*60)
    
    # 1. Load dữ liệu
    print(f"\n[1] Dang tai file so sanh tuong doi: {COMPARE_FILE}...")
    df_compare = load_compare_data(COMPARE_FILE)
    
    if df_compare is None or df_compare.empty:
        print("Khong doc duoc file so sanh. Ket thuc.")
        return
    
    print(f"+ File so sanh da tai thanh cong!")
    print(f"Khoang thoi gian: {df_compare.index.min().strftime('%Y-%m-%d')} den {df_compare.index.max().strftime('%Y-%m-%d')}")
    print(f"So tuan: {len(df_compare)}")
    
    print(f"\n[2] Dang tai {len(FILES_MAP)} file rieng le (de phan tich noi tai)...")
    df_total = load_all_data(FILES_MAP)
    
    if df_total is None or df_total.empty:
        print("Khong doc duoc file rieng le. Ket thuc.")
        return
    
    print("\n+ Tat ca du lieu da tai thanh cong!")
    print(f"So tu khoa: {len(df_total.columns)}")
    print(f"Cac tu khoa: {', '.join(df_total.columns)}")
    print("\nMau du lieu Compare_WW.csv (10 dong cuoi):")
    print(df_compare.tail(10))
    
    # 2. Tạo biểu đồ
    print("\n" + "="*60)
    print("VE BIEU DO SO SANH")
    print("="*60)
    
    create_comparison_chart(df_compare, f'{OUTPUT_DIR}/01_comparison_chart.png')
    print(f"+ Luu bieu do 1: {OUTPUT_DIR}/01_comparison_chart.png")
    
    create_ranking_chart(df_compare, f'{OUTPUT_DIR}/02_average_ranking.png')
    print(f"+ Luu bieu do 2: {OUTPUT_DIR}/02_average_ranking.png")
    
    # 3. Báo cáo
    print("\n" + "="*60)
    print("BAO CAO PHAN TICH CHI TIET")
    print("="*60)
    
    # Console output
    print("\n1. THOI DIEM DAT DINH (PEAK TIME):")
    for col in df_total.columns:
        max_val = df_total[col].max()
        max_date = df_total[col].idxmax().strftime('%Y-%m-%d')
        print(f"- {col}: Dat dinh {max_val} vao ngay {max_date}")
    
    print("\n2. XU HUONG DAI HAN (Phuong phap Hoi quy Tuyen tinh):")
    print("   LUU Y: Chi ket luan tin cay khi R² >= 0.7\n")
    for col in df_total.columns:
        metrics = calculate_trend_metrics(df_total[col])
        print(f"- {col}:")
        print(f"  + DO TIN CAY: R² = {metrics['r_squared']:.3f} ({metrics['reliability']})")
        print(f"  + Xu huong tong the (Slope): {metrics['slope_trend']} (slope={metrics['slope']:.3f})")
        print(f"  + Xu huong gan day (vs MA12): {metrics['ma_trend']}")
        print(f"  + Tang truong trung binh/tuan: {metrics['cmgr']:+.2f}% ({metrics['cmgr_trend']})")
        print(f"  + Gia tri: {metrics['start_value']:.1f} (dau) -> {metrics['end_value']:.1f} (cuoi) trong {metrics['num_periods']} tuan")
        print(f"  => KET LUAN: {metrics['final_trend']}")
    
    print("\n3. XEP HANG THEO MUC DO QUAN TAM TRUNG BINH:")
    for rank, (keyword, val) in enumerate(df_total.mean().sort_values(ascending=False).items(), 1):
        print(f"{rank}. {keyword}: {val:.2f}")
    
    print("\n4. TRUNG BINH MUC DO QUAN TAM THEO QUY:")
    quarterly = df_total.resample('QE').mean()
    print(quarterly)
    
    print("\n5. DO BIEN DONG (STANDARD DEVIATION):")
    for col in df_total.columns:
        std = df_total[col].std()
        label = "Bien dong cao" if std > 20 else "Trung binh" if std > 10 else "Thap"
        print(f"- {col}: {std:.2f} ({label})")
    
    # Ghi file báo cáo
    report_file = f'{OUTPUT_DIR}/bao_cao_phan_tich.txt'
    generate_report(df_compare, df_total, report_file)
    print(f"\n+ Luu bao cao: {report_file}")
    
    # 4. Rolling average
    print("\n" + "="*60)
    print("VE BIEU DO XU HUONG (ROLLING AVERAGE)")
    print("="*60)
    create_rolling_average_chart(df_total, ROLLING_WINDOW_DEFAULT, f'{OUTPUT_DIR}/03_rolling_average.png')
    print(f"+ Luu bieu do 3: {OUTPUT_DIR}/03_rolling_average.png")
    
    # 5. Correlation heatmap
    print("\n" + "="*60)
    print("VE BIEU DO TUONG QUAN (CORRELATION HEATMAP)")
    print("="*60)
    create_correlation_heatmap(df_total, f'{OUTPUT_DIR}/04_correlation_heatmap.png')
    print(f"+ Luu bieu do 4: {OUTPUT_DIR}/04_correlation_heatmap.png")
    
    # Done
    print("\n" + "="*60)
    print("HOAN THANH PHAN TICH!")
    print("="*60)
    print(f"\nTat ca ket qua da duoc luu vao thu muc: {OUTPUT_DIR}/")
    print("Cac file bao gom:")
    print("  - 01_comparison_chart.png: Bieu do so sanh theo thoi gian")
    print("  - 02_average_ranking.png: Xep hang tu khoa")
    print("  - 03_rolling_average.png: Xu huong trung binh")
    print("  - 04_correlation_heatmap.png: Ma tran tuong quan")
    print("  - bao_cao_phan_tich.txt: Bao cao chi tiet")
    print("\n+ Da hoan thanh!")


if __name__ == "__main__":
    main()
