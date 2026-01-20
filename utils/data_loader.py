"""
Data loading utilities cho Google Trends
"""
import pandas as pd
import streamlit as st


def load_compare_data(compare_file):
    """
    Load file Compare_WW.csv - So sánh mức độ quan tâm TƯƠNG ĐỐI giữa các keyword.
    File này được Google Trends export cùng lúc, nên thể hiện đúng tương quan.
    
    Args:
        compare_file (str): Đường dẫn đến Compare_WW.csv
        
    Returns:
        pd.DataFrame: DataFrame với index là Week và columns là các keyword
    """
    try:
        df = pd.read_csv(compare_file, skiprows=2)
        df.columns = ['Week', 'ChatGPT', 'Claude', 'Gemini', 'Deepseek']
        df['Week'] = pd.to_datetime(df['Week'])
        
        # Xử lý "<1" thành 0
        for col in ['ChatGPT', 'Claude', 'Gemini', 'Deepseek']:
            df[col] = df[col].replace('<1', 0)
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Không set_index để giữ Week column cho dashboard
        return df
    except Exception as e:
        print(f"Loi khi doc file {compare_file}: {e}")
        return None


def load_single_keyword_data(file_path, keyword_name):
    """
    Hàm đọc file CSV riêng lẻ cho một từ khóa từ Google Trends.
    Mỗi file được chuẩn hóa độc lập (100 = đỉnh của riêng nó).
    
    Args:
        file_path (str): Đường dẫn file CSV
        keyword_name (str): Tên keyword
        
    Returns:
        pd.DataFrame: DataFrame với index là Week và column là keyword
    """
    try:
        df = pd.read_csv(file_path, skiprows=2)
        df.columns = ['Week', keyword_name]
        df['Week'] = pd.to_datetime(df['Week'])
        df[keyword_name] = df[keyword_name].replace('<1', 0)
        df[keyword_name] = pd.to_numeric(df[keyword_name], errors='coerce')
        df.set_index('Week', inplace=True)
        return df
    except Exception as e:
        print(f"Loi khi doc file {file_path}: {e}")
        return None


def load_all_data(files_map):
    """
    Load tất cả các file RIÊNG LẺ - Dùng để phân tích SỨC KHỎE NỘI TẠI của từng keyword.
    Mỗi file được chuẩn hóa độc lập (100 = đỉnh của riêng keyword đó).
    
    Args:
        files_map (dict): Dict mapping keyword -> file path
        
    Returns:
        pd.DataFrame: Merged DataFrame với tất cả keywords
    """
    dfs = []
    for keyword, file_path in files_map.items():
        df_temp = load_single_keyword_data(file_path, keyword)
        if df_temp is not None:
            dfs.append(df_temp)
    
    if not dfs:
        return None
    
    # Merge tất cả dataframes theo index (Week)
    df_merged = pd.concat(dfs, axis=1, join='outer')
    df_merged.sort_index(inplace=True)
    df_merged.fillna(0, inplace=True)
    df_merged.reset_index(inplace=True)  # Reset để có Week column
    
    return df_merged


# Streamlit cached versions
@st.cache_data
def load_compare_data_cached(compare_file):
    """Cached version cho Streamlit"""
    return load_compare_data(compare_file)


@st.cache_data
def load_single_keyword_cached(file_path, keyword_name):
    """Cached version cho Streamlit"""
    return load_single_keyword_data(file_path, keyword_name)


@st.cache_data
def load_all_data_cached(files_map_tuple):
    """
    Cached version cho Streamlit.
    Note: Phải convert dict -> tuple để cache được
    """
    files_map = dict(files_map_tuple)
    return load_all_data(files_map)


# ====== HÀM LOAD DỮ LIỆU VIỆT NAM ======
def load_compare_data_vn(compare_file):
    """
    Load file Compare_VN.csv - So sánh mức độ quan tâm TƯƠNG ĐỐI giữa các keyword tại Việt Nam.
    
    Args:
        compare_file (str): Đường dẫn đến multiTimeline_Compare_VN.csv
        
    Returns:
        pd.DataFrame: DataFrame với Week column và columns là các keyword
    """
    try:
        df = pd.read_csv(compare_file, skiprows=2)
        # Rename columns - format khác so với data toàn cầu
        df.columns = ['Week', 'ChatGPT', 'Gemini', 'Claude', 'Deepseek']
        df['Week'] = pd.to_datetime(df['Week'])
        
        # Xử lý "<1" thành 0
        for col in ['ChatGPT', 'Claude', 'Gemini', 'Deepseek']:
            df[col] = df[col].replace('<1', 0)
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        return df
    except Exception as e:
        print(f"Loi khi doc file VN {compare_file}: {e}")
        return None


def load_single_keyword_data_vn(file_path, keyword_name):
    """
    Hàm đọc file CSV riêng lẻ cho một từ khóa từ Google Trends Việt Nam.
    Mỗi file được chuẩn hóa độc lập (100 = đỉnh của riêng nó).
    
    Args:
        file_path (str): Đường dẫn file CSV
        keyword_name (str): Tên keyword
        
    Returns:
        pd.DataFrame: DataFrame với index là Week và column là keyword
    """
    try:
        df = pd.read_csv(file_path, skiprows=2)
        # Format: Tuần, keyword: (Việt Nam)
        df.columns = ['Week', keyword_name]
        df['Week'] = pd.to_datetime(df['Week'])
        df[keyword_name] = df[keyword_name].replace('<1', 0)
        df[keyword_name] = pd.to_numeric(df[keyword_name], errors='coerce')
        df.set_index('Week', inplace=True)
        return df
    except Exception as e:
        print(f"Loi khi doc file VN {file_path}: {e}")
        return None


def load_all_data_vn(files_map):
    """
    Load tất cả các file RIÊNG LẺ cho Việt Nam - Phân tích SỨC KHỎE NỘI TẠI.
    
    Args:
        files_map (dict): Dict mapping keyword -> file path
        
    Returns:
        pd.DataFrame: Merged DataFrame với tất cả keywords
    """
    dfs = []
    for keyword, file_path in files_map.items():
        df_temp = load_single_keyword_data_vn(file_path, keyword)
        if df_temp is not None:
            dfs.append(df_temp)
    
    if not dfs:
        return None
    
    # Merge tất cả dataframes theo index (Week)
    df_merged = pd.concat(dfs, axis=1, join='outer')
    df_merged.sort_index(inplace=True)
    df_merged.fillna(0, inplace=True)
    df_merged.reset_index(inplace=True)  # Reset để có Week column
    
    return df_merged


@st.cache_data
def load_compare_data_vn_cached(compare_file):
    """Cached version cho Streamlit - VN data"""
    return load_compare_data_vn(compare_file)


@st.cache_data
def load_all_data_vn_cached(files_map_tuple):
    """
    Cached version cho Streamlit - VN data.
    Note: Phải convert dict -> tuple để cache được
    """
    files_map = dict(files_map_tuple)
    return load_all_data_vn(files_map)
