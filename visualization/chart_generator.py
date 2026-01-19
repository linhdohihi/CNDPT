"""
Chart generation utilities using Matplotlib
"""
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import rcParams
import pandas as pd
from config.settings import (
    CHART_COLORS, MPL_FONT, MPL_DPI,
    MPL_FIGSIZE_LARGE, MPL_FIGSIZE_MEDIUM
)

# Cấu hình font
rcParams['font.sans-serif'] = [MPL_FONT]
rcParams['axes.unicode_minus'] = False


def create_comparison_chart(df_compare, output_path):
    """
    Tạo biểu đồ so sánh mức độ quan tâm tuyệt đối
    
    Args:
        df_compare (pd.DataFrame): DataFrame từ Compare_WW.csv
        output_path (str): Đường dẫn lưu file
    """
    plt.figure(figsize=MPL_FIGSIZE_LARGE)
    
    for idx, column in enumerate(df_compare.columns):
        plt.plot(df_compare.index, df_compare[column], 
                 label=column, linewidth=2.5, 
                 color=CHART_COLORS[idx % len(CHART_COLORS)],
                 marker='o', markersize=2, alpha=0.8)
    
    plt.title('So sanh Muc do Quan tam TUONG DOI (Google Trends)', 
              fontsize=18, fontweight='bold', pad=20)
    plt.xlabel('Thoi gian (Tuan)', fontsize=14, fontweight='bold')
    plt.ylabel('Chi so quan tam tuong doi (0-100)', fontsize=14, fontweight='bold')
    plt.legend(fontsize=12, loc='best', framealpha=0.9)
    plt.grid(True, linestyle='--', alpha=0.4)
    
    # Thêm chú thích
    plt.text(0.02, 0.98, 'Chu y: Dua tren file Compare_WW.csv (cung scale)', 
             transform=plt.gca().transAxes, fontsize=10, verticalalignment='top',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    # Định dạng trục thời gian
    plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    plt.gca().xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=MPL_DPI, bbox_inches='tight')
    plt.close()


def create_ranking_chart(df_compare, output_path):
    """
    Tạo biểu đồ xếp hạng theo trung bình
    
    Args:
        df_compare (pd.DataFrame): DataFrame từ Compare_WW.csv
        output_path (str): Đường dẫn lưu file
    """
    plt.figure(figsize=MPL_FIGSIZE_MEDIUM)
    avg_interest = df_compare.mean().sort_values(ascending=False)
    bars = plt.bar(range(len(avg_interest)), avg_interest.values, 
                   color=CHART_COLORS, alpha=0.8, edgecolor='black', linewidth=1.5)
    plt.xticks(range(len(avg_interest)), avg_interest.index, 
               fontsize=12, fontweight='bold')
    plt.ylabel('Chi so quan tam trung binh', fontsize=14, fontweight='bold')
    plt.title('Xep hang Tu khoa theo Muc do Quan tam Trung binh', 
              fontsize=16, fontweight='bold', pad=20)
    plt.grid(axis='y', linestyle='--', alpha=0.4)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height,
                 f'{height:.1f}',
                 ha='center', va='bottom', fontsize=11, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=MPL_DPI, bbox_inches='tight')
    plt.close()


def create_rolling_average_chart(df_total, rolling_window, output_path):
    """
    Tạo biểu đồ xu hướng với moving average
    
    Args:
        df_total (pd.DataFrame): DataFrame từ file riêng lẻ
        rolling_window (int): Cửa sổ rolling average
        output_path (str): Đường dẫn lưu file
    """
    plt.figure(figsize=MPL_FIGSIZE_LARGE)
    
    for idx, column in enumerate(df_total.columns):
        # Đường chính
        plt.plot(df_total.index, df_total[column], 
                 label=f"{column} (Original)", linewidth=2, 
                 color=CHART_COLORS[idx % len(CHART_COLORS)],
                 alpha=0.5)
        
        # Đường Rolling Average
        rolling_data = df_total[column].rolling(window=rolling_window).mean()
        plt.plot(df_total.index, rolling_data, 
                 label=f"{column} (MA{rolling_window})", linewidth=3, 
                 color=CHART_COLORS[idx % len(CHART_COLORS)])
    
    plt.title(f'Xu huong voi Moving Average {rolling_window} tuan', 
              fontsize=18, fontweight='bold', pad=20)
    plt.xlabel('Thoi gian (Tuan)', fontsize=14, fontweight='bold')
    plt.ylabel('Chi so quan tam (0-100)', fontsize=14, fontweight='bold')
    plt.legend(fontsize=10, loc='best', framealpha=0.9, ncol=2)
    plt.grid(True, linestyle='--', alpha=0.4)
    
    plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    plt.gca().xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=MPL_DPI, bbox_inches='tight')
    plt.close()


def create_correlation_heatmap(df_total, output_path):
    """
    Tạo heatmap tương quan giữa các keyword
    
    Args:
        df_total (pd.DataFrame): DataFrame từ file riêng lẻ
        output_path (str): Đường dẫn lưu file
    """
    import numpy as np
    
    plt.figure(figsize=MPL_FIGSIZE_MEDIUM)
    
    # Tính correlation matrix
    corr_matrix = df_total.corr()
    
    # Vẽ heatmap
    im = plt.imshow(corr_matrix, cmap='coolwarm', aspect='auto', vmin=-1, vmax=1)
    
    # Cấu hình
    plt.colorbar(im, label='He so tuong quan')
    plt.xticks(range(len(corr_matrix.columns)), corr_matrix.columns, 
               rotation=45, ha='right', fontsize=11, fontweight='bold')
    plt.yticks(range(len(corr_matrix.index)), corr_matrix.index, 
               fontsize=11, fontweight='bold')
    plt.title('Ma tran Tuong quan giua cac Tu khoa', 
              fontsize=16, fontweight='bold', pad=20)
    
    # Thêm giá trị vào ô
    for i in range(len(corr_matrix)):
        for j in range(len(corr_matrix.columns)):
            text = plt.text(j, i, f'{corr_matrix.iloc[i, j]:.2f}',
                           ha="center", va="center", color="black", 
                           fontweight='bold', fontsize=11)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=MPL_DPI, bbox_inches='tight')
    plt.close()
