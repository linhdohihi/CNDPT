"""
Trend analysis utilities - Linear Regression, Moving Average, Growth Rate
"""
import numpy as np
from scipy import stats
from config.settings import MA_WINDOW, SLOPE_STRONG_INCREASE, SLOPE_MODERATE_INCREASE
from config.settings import SLOPE_MODERATE_DECREASE, SLOPE_STRONG_DECREASE, R_SQUARED_THRESHOLD


def calculate_linear_regression(data_series):
    """
    Tính hồi quy tuyến tính cho time series data
    
    Args:
        data_series (pd.Series): Series dữ liệu với index là datetime
        
    Returns:
        dict: {'slope', 'r_squared', 'p_value', 'trend_label'}
    """
    # Lọc dữ liệu có giá trị
    non_zero_data = data_series[data_series > 0]
    
    if len(non_zero_data) < 2:
        return {
            'slope': 0,
            'r_squared': 0,
            'p_value': 1,
            'trend_label': 'KHONG DU DU LIEU'
        }
    
    # Chuẩn bị dữ liệu
    x = np.arange(len(non_zero_data))
    y = non_zero_data.values
    
    # Tính Linear Regression
    slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
    r_squared = r_value ** 2
    
    # Phân loại xu hướng
    if slope >= SLOPE_STRONG_INCREASE:
        if r_squared >= R_SQUARED_THRESHOLD:
            trend_label = "TANG MANH"
        else:
            trend_label = "TANG MANH (R² thap)"
    elif slope >= SLOPE_MODERATE_INCREASE:
        if r_squared >= R_SQUARED_THRESHOLD:
            trend_label = "TANG NHE"
        else:
            trend_label = "TANG NHE (R² thap)"
    elif slope <= SLOPE_STRONG_DECREASE:
        if r_squared >= R_SQUARED_THRESHOLD:
            trend_label = "GIAM MANH"
        else:
            trend_label = "GIAM MANH (R² thap)"
    elif slope <= SLOPE_MODERATE_DECREASE:
        if r_squared >= R_SQUARED_THRESHOLD:
            trend_label = "GIAM NHE"
        else:
            trend_label = "GIAM NHE (R² thap)"
    else:
        trend_label = "ON DINH"
    
    return {
        'slope': slope,
        'r_squared': r_squared,
        'p_value': p_value,
        'trend_label': trend_label,
        'start_value': non_zero_data.iloc[0],
        'end_value': non_zero_data.iloc[-1],
        'num_periods': len(non_zero_data)
    }


def calculate_ma_trend(data_series, window=MA_WINDOW):
    """
    So sánh giá trị hiện tại với Moving Average
    
    Args:
        data_series (pd.Series): Series dữ liệu
        window (int): Cửa sổ MA
        
    Returns:
        dict: {'current_value', 'ma_value', 'trend_label'}
    """
    non_zero_data = data_series[data_series > 0]
    
    if len(non_zero_data) < window:
        return {
            'current_value': non_zero_data.iloc[-1] if len(non_zero_data) > 0 else 0,
            'ma_value': 0,
            'trend_label': 'Chua du du lieu'
        }
    
    current_val = non_zero_data.iloc[-1]
    ma_val = non_zero_data.iloc[-window:].mean()
    
    diff_percent = ((current_val - ma_val) / ma_val * 100) if ma_val > 0 else 0
    
    if diff_percent > 5:
        trend_label = "Tren MA (Tang)"
    elif diff_percent < -5:
        trend_label = "Duoi MA (Giam)"
    else:
        trend_label = "Gan MA (On dinh)"
    
    return {
        'current_value': current_val,
        'ma_value': ma_val,
        'diff_percent': diff_percent,
        'trend_label': trend_label
    }


def calculate_compound_growth_rate(data_series):
    """
    Tính Compound Growth Rate (CMGR)
    
    Args:
        data_series (pd.Series): Series dữ liệu
        
    Returns:
        dict: {'cmgr_percent', 'trend_label'}
    """
    non_zero_data = data_series[data_series > 0]
    
    if len(non_zero_data) < 2:
        return {'cmgr_percent': 0, 'trend_label': 'Khong xac dinh'}
    
    start_val = non_zero_data.iloc[0]
    end_val = non_zero_data.iloc[-1]
    num_periods = len(non_zero_data)
    
    if start_val > 0:
        cmgr = (end_val / start_val) ** (1 / num_periods) - 1
        cmgr_percent = cmgr * 100
        
        if cmgr_percent > 5:
            trend_label = "Tang nhanh"
        elif cmgr_percent > 1:
            trend_label = "Tang vua"
        elif cmgr_percent > -1:
            trend_label = "On dinh"
        elif cmgr_percent > -5:
            trend_label = "Giam vua"
        else:
            trend_label = "Giam nhanh"
    else:
        cmgr_percent = 0
        trend_label = "Khong xac dinh"
    
    return {
        'cmgr_percent': cmgr_percent,
        'trend_label': trend_label
    }


def calculate_recent_momentum(data_series, recent_window=4):
    """
    Tính momentum gần đây (4 tuần gần nhất so với 4 tuần trước đó)
    
    Args:
        data_series (pd.Series): Series dữ liệu
        recent_window (int): Số tuần để tính momentum
        
    Returns:
        dict: {'recent_change_percent', 'recent_avg', 'prev_avg'}
    """
    non_zero_data = data_series[data_series > 0]
    
    if len(non_zero_data) < recent_window * 2:
        return {
            'recent_change_percent': 0,
            'recent_avg': 0,
            'prev_avg': 0
        }
    
    recent_avg = non_zero_data.iloc[-recent_window:].mean()
    prev_avg = non_zero_data.iloc[-recent_window*2:-recent_window].mean()
    
    recent_change = ((recent_avg - prev_avg) / prev_avg) * 100 if prev_avg > 0 else 0
    
    return {
        'recent_change_percent': recent_change,
        'recent_avg': recent_avg,
        'prev_avg': prev_avg
    }


def calculate_trend_metrics(data_series, keyword_name=None):
    """
    Tính tất cả các chỉ số xu hướng cho một keyword
    
    Args:
        data_series (pd.Series): Series dữ liệu
        keyword_name (str): Tên keyword (dùng cho logging)
        
    Returns:
        dict: Tổng hợp tất cả metrics
    """
    # 1. Linear Regression
    regression = calculate_linear_regression(data_series)
    
    # 2. Moving Average
    ma_trend = calculate_ma_trend(data_series)
    
    # 3. Compound Growth Rate
    cmgr = calculate_compound_growth_rate(data_series)
    
    # 4. Recent Momentum
    momentum = calculate_recent_momentum(data_series)
    
    # 5. Kết luận cuối cùng - XÉT R² TRƯỚC
    r_squared = regression['r_squared']
    slope_trend = regression['trend_label']
    
    # Nếu R² thấp (< 0.7) -> Xu hướng KHÔNG TIN CẬY
    if r_squared < R_SQUARED_THRESHOLD:
        if "TANG" in slope_trend:
            final_trend = f"Xu huong TANG NGOAI NHUNG KHONG TIN CAY (R²={r_squared:.3f} thap)"
            reliability = "THAP"
        elif "GIAM" in slope_trend:
            final_trend = f"Xu huong GIAM NGOAI NHUNG KHONG TIN CAY (R²={r_squared:.3f} thap)"
            reliability = "THAP"
        else:
            final_trend = f"Xu huong KHONG RO RANG (R²={r_squared:.3f} thap)"
            reliability = "THAP"
    else:
        # R² cao (>= 0.7) -> Kết luận tin cậy
        reliability = "CAO"
        if "TANG" in slope_trend:
            if momentum['recent_change_percent'] < -10:
                final_trend = f"{slope_trend} (dang cham lai, R²={r_squared:.3f} TIN CAY)"
            else:
                final_trend = f"{slope_trend} (R²={r_squared:.3f} TIN CAY)"
        elif "GIAM" in slope_trend:
            if momentum['recent_change_percent'] > 10:
                final_trend = f"{slope_trend} (dang phuc hoi, R²={r_squared:.3f} TIN CAY)"
            else:
                final_trend = f"{slope_trend} (R²={r_squared:.3f} TIN CAY)"
        else:
            final_trend = f"{slope_trend} (R²={r_squared:.3f} TIN CAY)"
    
    return {
        # Regression
        'slope': regression['slope'],
        'r_squared': regression['r_squared'],
        'slope_trend': slope_trend,
        'start_value': regression.get('start_value', 0),
        'end_value': regression.get('end_value', 0),
        'num_periods': regression.get('num_periods', 0),
        
        # Moving Average
        'ma_trend': ma_trend['trend_label'],
        'current_value': ma_trend['current_value'],
        'ma_value': ma_trend['ma_value'],
        
        # CMGR
        'cmgr': cmgr['cmgr_percent'],
        'cmgr_trend': cmgr['trend_label'],
        
        # Momentum
        'recent_change': momentum['recent_change_percent'],
        'recent_avg': momentum['recent_avg'],
        'prev_avg': momentum['prev_avg'],
        
        # Final - with reliability flag
        'final_trend': final_trend,
        'reliability': reliability  # CAO hoặc THAP
    }

