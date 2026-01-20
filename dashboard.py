"""
Dashboard Streamlit - Google Trends Analysis
Hiển thị phân tích xu hướng với R² reliability
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from config.settings import *
from utils.data_loader import (
    load_compare_data, load_all_data,
    load_compare_data_vn, load_all_data_vn
)
from utils.trend_analyzer import calculate_trend_metrics

# ====== PAGE CONFIG ======
st.set_page_config(
    page_title="Google Trends Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ====== CUSTOM CSS ======
st.markdown("""
    <style>
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    h1 {
        color: #1f77b4;
        border-bottom: 3px solid #1f77b4;
        padding-bottom: 10px;
    }
    h2 {
        color: #ff7f0e;
        border-bottom: 2px solid #ff7f0e;
        padding-bottom: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# ====== LOAD DỮ LIỆU ======
@st.cache_data
def load_data():
    """Load cả 2 nguồn dữ liệu Worldwide"""
    df_compare = load_compare_data(COMPARE_FILE)  # Compare_WW.csv - So sánh tuyệt đối
    df_single = load_all_data(FILES_MAP)  # Individual files - Phân tích nội tại
    return df_compare, df_single

@st.cache_data
def load_data_vn():
    """Load dữ liệu Việt Nam"""
    df_compare_vn = load_compare_data_vn(COMPARE_FILE_VN)  # Compare_VN.csv
    df_single_vn = load_all_data_vn(FILES_MAP_VN)  # Individual files VN
    return df_compare_vn, df_single_vn

df_compare, df_single = load_data()
df_compare_vn, df_single_vn = load_data_vn()

if df_compare is None or df_single is None:
    st.error("❌ Không thể load dữ liệu toàn cầu!")
    st.stop()

if df_compare_vn is None or df_single_vn is None:
    st.warning("⚠️ Không thể load dữ liệu Việt Nam - Một số tính năng sẽ bị hạn chế")
    has_vn_data = False
else:
    has_vn_data = True

keywords = ['ChatGPT', 'Claude', 'Gemini', 'Deepseek']

# ====== HEADER ======
st.markdown("# 📊 Dashboard Phân tích Google Trends")
st.markdown("### Phân tích Hành vi Người dùng từ Dữ liệu Tìm kiếm")

# ====== CHỌN KHU VỰC ======
region_col1, region_col2 = st.columns([1, 3])
with region_col1:
    data_region = st.radio(
        "🌍 Chọn khu vực dữ liệu:",
        ["🌐 Toàn cầu (Worldwide)", "🇻🇳 Việt Nam"],
        horizontal=True
    )

is_vn_mode = "Việt Nam" in data_region

# Chọn dữ liệu theo khu vực
if is_vn_mode and has_vn_data:
    df_compare_active = df_compare_vn.copy()
    df_single_active = df_single_vn.copy()
    region_label = "Việt Nam"
    region_emoji = "🇻🇳"
else:
    df_compare_active = df_compare.copy()
    df_single_active = df_single.copy()
    region_label = "Toàn cầu"
    region_emoji = "🌐"

if is_vn_mode and not has_vn_data:
    st.error("❌ Dữ liệu Việt Nam không khả dụng! Đang hiển thị dữ liệu toàn cầu.")
    is_vn_mode = False

st.markdown("---")

# ====== SIDEBAR ======
with st.sidebar:
    st.image("https://www.gstatic.com/images/branding/googlelogo/svg/googlelogo_clr_74x24px.svg", width=150)
    st.markdown("## ⚙️ Cấu hình")
    
    # Hiển thị khu vực đang chọn
    st.info(f"{region_emoji} Đang xem: **{region_label}**")
    
    # Chọn từ khóa
    selected_keywords = st.multiselect(
        "Chọn từ khóa để phân tích:",
        keywords,
        default=keywords
    )
    
    # Chọn khoảng thời gian
    st.markdown("### 📅 Khoảng thời gian")
    min_date = df_single_active['Week'].min().date()
    max_date = df_single_active['Week'].max().date()
    
    date_range = st.date_input(
        "Từ - Đến:",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    # Tùy chọn hiển thị
    st.markdown("### 🎨 Tùy chọn hiển thị")
    show_rolling_avg = st.checkbox(
        "📈 Hiển thị đường trung bình trượt (Moving Average)", 
        value=True,
        help="Làm mượt biến động để thấy xu hướng rõ hơn"
    )
    
    if show_rolling_avg:
        rolling_window = st.slider(
            "Cửa sổ trung bình (tuần):", 
            min_value=2, 
            max_value=12, 
            value=4,
            help=f"Tính trung bình {4} tuần liền kề"
        )
        st.caption(f"📊 Đang sử dụng MA{rolling_window}")
    else:
        rolling_window = 4
    
    st.markdown("---")
    st.markdown(f"**📈 Thông tin Dữ liệu ({region_label}):**")
    st.info(f"📊 Tổng số tuần: {len(df_single_active)}")
    st.info(f"📅 Từ: {min_date}")
    st.info(f"📅 Đến: {max_date}")

# ====== FILTER DATA ======
if len(date_range) == 2:
    mask_single = (df_single_active['Week'].dt.date >= date_range[0]) & (df_single_active['Week'].dt.date <= date_range[1])
    df_filtered_single = df_single_active[mask_single].copy()
    
    mask_compare = (df_compare_active['Week'].dt.date >= date_range[0]) & (df_compare_active['Week'].dt.date <= date_range[1])
    df_filtered_compare = df_compare_active[mask_compare].copy()
else:
    df_filtered_single = df_single_active.copy()
    df_filtered_compare = df_compare_active.copy()

if not selected_keywords:
    st.warning("⚠️ Vui lòng chọn ít nhất một từ khóa!")
    st.stop()

# ====== KPI METRICS ======
st.markdown(f"## 📈 Chỉ số Tổng quan - {region_emoji} {region_label}")

cols = st.columns(len(selected_keywords))
for idx, keyword in enumerate(selected_keywords):
    with cols[idx]:
        avg_val = df_filtered_compare[keyword].mean()
        max_val = df_filtered_compare[keyword].max()
        current_val = df_filtered_compare[keyword].iloc[-1]
        delta = current_val - df_filtered_compare[keyword].iloc[0]
        
        st.metric(
            label=f"🔍 {keyword}",
            value=f"{current_val:.1f}",
            delta=f"{delta:+.1f}",
            help=f"Trung bình: {avg_val:.1f} | Đỉnh: {max_val:.1f}"
        )

st.markdown("---")

# ====== TAB LAYOUT ======
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 So sánh Xu hướng", 
    "📉 Phân tích Chi tiết", 
    "🔥 Heatmap", 
    "🌐 So sánh VN vs Toàn cầu",
    "📋 Dữ liệu Thô"
])

with tab1:
    st.markdown(f"## 📊 Biểu đồ So sánh Mức độ Quan tâm - {region_emoji} {region_label}")
    if is_vn_mode:
        st.info("💡 **Nguồn**: multiTimeline_Compare_VN.csv - So sánh TƯƠNG ĐỐI giữa các keyword tại Việt Nam")
    else:
        st.info("💡 **Nguồn**: Compare_WW.csv - So sánh TƯƠNG ĐỐI giữa các keyword trên cùng scale. VD: Deepseek 28 = 28% mức ChatGPT 44")
    
    # Biểu đồ đường
    fig = go.Figure()
    
    for idx, keyword in enumerate(selected_keywords):
        # Đường chính
        fig.add_trace(go.Scatter(
            x=df_filtered_compare['Week'],
            y=df_filtered_compare[keyword],
            mode='lines+markers',
            name=keyword,
            line=dict(color=CHART_COLORS[idx % len(CHART_COLORS)], width=3),
            marker=dict(size=4),
            hovertemplate='<b>%{fullData.name}</b><br>' +
                        'Ngày: %{x|%Y-%m-%d}<br>' +
                        'Quan tâm: %{y:.1f}<extra></extra>'
        ))
        
        # Đường MA nếu được chọn
        if show_rolling_avg:
            rolling_data = df_filtered_compare[keyword].rolling(window=rolling_window).mean()
            fig.add_trace(go.Scatter(
                x=df_filtered_compare['Week'],
                y=rolling_data,
                mode='lines',
                name=f"{keyword} (MA{rolling_window})",
                line=dict(color=CHART_COLORS[idx % len(CHART_COLORS)], width=2, dash='dash'),
                opacity=0.6,
                hovertemplate='<b>%{fullData.name}</b><br>' +
                            'Ngày: %{x|%Y-%m-%d}<br>' +
                            'Giá trị TB: %{y:.1f}<extra></extra>'
            ))
    
    fig.update_layout(
        title=f"Mức độ Quan tâm Tương đối - {region_label}",
        xaxis_title="Thời gian",
        yaxis_title="Chỉ số Quan tâm (0-100)",
        hovermode='x unified',
        template='plotly_white',
        height=500,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig, width='stretch')
    
    # Bảng thống kê
    st.markdown("### 📊 Thống kê So sánh")
    summary_data = []
    for keyword in selected_keywords:
        data = df_filtered_compare[keyword]
        summary_data.append({
            'Từ khóa': keyword,
            'Hiện tại': f"{data.iloc[-1]:.1f}",
            'Trung bình': f"{data.mean():.1f}",
            'Cao nhất': f"{data.max():.1f}",
            'Thấp nhất': f"{data.min():.1f}",
            'Độ lệch chuẩn': f"{data.std():.1f}"
        })
    
    summary_df = pd.DataFrame(summary_data)
    st.dataframe(summary_df, width='stretch')

with tab2:
    st.markdown(f"## 📉 Phân tích Chi tiết - Sức khỏe Nội tại ({region_emoji} {region_label})")
    if is_vn_mode:
        st.info("💡 **Nguồn**: File riêng lẻ VN - Phân tích xu hướng tại thị trường Việt Nam")
    else:
        st.info("💡 **Nguồn**: File riêng lẻ - Phân tích xu hướng TƯƠNG ĐỐI so với chính keyword đó. Mỗi file chuẩn hóa độc lập (100 = đỉnh của riêng nó)")
    st.warning("⚠️ **Lưu ý**: Chỉ kết luận đáng tin cậy khi **R² ≥ 0.7**")
    
    for keyword in selected_keywords:
        st.markdown(f"### 🔍 {keyword}")
        
        # Set index để tính metrics
        data_series = df_filtered_single.set_index('Week')[keyword]
        
        # Tính metrics với R² reliability
        metrics = calculate_trend_metrics(data_series)
        
        # Hiển thị reliability badge TRƯỚC
        col_badge1, col_badge2 = st.columns([1, 3])
        with col_badge1:
            if metrics['reliability'] == 'CAO':
                st.success(f"✅ **TIN CẬY CAO**")
            else:
                st.error(f"⚠️ **KHÔNG TIN CẬY**")
        
        with col_badge2:
            st.metric("R² (Độ tin cậy)", f"{metrics['r_squared']:.3f}", 
                     help="R² ≥ 0.7: Tin cậy cao | R² < 0.7: Không tin cậy")
        
        # Metrics trong 3 cột
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("📈 Xu hướng Tổng thể", metrics['slope_trend'])
            st.metric("📐 Hệ số góc (Slope)", f"{metrics['slope']:.4f}")
        
        with col2:
            st.metric("📊 So sánh MA", metrics['ma_trend'])
            st.metric("💹 CMGR (%/tuần)", f"{metrics['cmgr']:.2f}%")
        
        with col3:
            st.metric("🔥 Momentum Gần đây", f"{metrics['recent_change']:+.1f}%")
            st.metric("📌 Kết luận", metrics['final_trend'])
        
        # Cảnh báo nếu R² thấp
        if metrics['reliability'] == 'THAP':
            st.warning(f"⚠️ **Cảnh báo**: R² = {metrics['r_squared']:.3f} < 0.7 → Xu hướng không rõ ràng, dữ liệu phân tán cao")
        
        # Biểu đồ
        fig_detail = go.Figure()
        
        fig_detail.add_trace(go.Scatter(
            x=df_filtered_single['Week'],
            y=df_filtered_single[keyword],
            mode='lines+markers',
            name='Giá trị thực',
            line=dict(color='#1f77b4', width=2),
            marker=dict(size=6)
        ))
        
        if show_rolling_avg:
            rolling_data = df_filtered_single[keyword].rolling(window=rolling_window).mean()
            fig_detail.add_trace(go.Scatter(
                x=df_filtered_single['Week'],
                y=rolling_data,
                mode='lines',
                name=f'MA{rolling_window}',
                line=dict(color='#ff7f0e', width=2, dash='dash')
            ))
        
        fig_detail.update_layout(
            title=f"Xu hướng Nội tại của {keyword} (từ file riêng)",
            xaxis_title="Thời gian",
            yaxis_title="Chỉ số (0-100)",
            template='plotly_white',
            height=400
        )
        
        st.plotly_chart(fig_detail, width='stretch')
        st.markdown("---")

with tab3:
    st.markdown(f"## 🔥 Heatmap So sánh - {region_emoji} {region_label}")
    if is_vn_mode:
        st.info("💡 **Nguồn**: multiTimeline_Compare_VN.csv - So sánh tại Việt Nam")
    else:
        st.info("💡 **Nguồn**: Compare_WW.csv - So sánh tuyệt đối")
    
    # Heatmap
    heatmap_data = df_filtered_compare[['Week'] + selected_keywords].set_index('Week')
    
    fig_heatmap = go.Figure(data=go.Heatmap(
        z=heatmap_data.T.values,
        x=heatmap_data.index,
        y=selected_keywords,
        colorscale='YlOrRd',
        colorbar=dict(title="Mức độ<br>Quan tâm")
    ))
    
    fig_heatmap.update_layout(
        title="Heatmap Mức độ Quan tâm Theo Thời gian",
        xaxis_title="Thời gian",
        yaxis_title="Từ khóa",
        height=400
    )
    
    st.plotly_chart(fig_heatmap, width='stretch')
    
    # Correlation matrix
    st.markdown("### 🔗 Ma trận Tương quan")
    corr_matrix = df_filtered_compare[selected_keywords].corr()
    
    fig_corr = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.columns,
        colorscale='RdBu',
        zmid=0,
        colorbar=dict(title="Hệ số<br>Tương quan"),
        text=corr_matrix.values,
        texttemplate='%{text:.2f}',
        textfont={"size": 12}
    ))
    
    fig_corr.update_layout(
        title="Ma trận Tương quan Giữa các Từ khóa",
        height=400
    )
    
    st.plotly_chart(fig_corr, width='stretch')

with tab4:
    st.markdown("## 🌐 So sánh Việt Nam vs Toàn cầu")
    
    if has_vn_data:
        st.info("💡 So sánh mức độ quan tâm giữa thị trường Việt Nam và toàn cầu cho từng keyword")
        
        # Filter dữ liệu VN theo date_range
        if len(date_range) == 2:
            mask_vn = (df_compare_vn['Week'].dt.date >= date_range[0]) & (df_compare_vn['Week'].dt.date <= date_range[1])
            df_vn_filtered = df_compare_vn[mask_vn].copy()
            
            mask_ww = (df_compare['Week'].dt.date >= date_range[0]) & (df_compare['Week'].dt.date <= date_range[1])
            df_ww_filtered = df_compare[mask_ww].copy()
        else:
            df_vn_filtered = df_compare_vn.copy()
            df_ww_filtered = df_compare.copy()
        
        for keyword in selected_keywords:
            st.markdown(f"### 🔍 {keyword}")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                avg_vn = df_vn_filtered[keyword].mean()
                avg_ww = df_ww_filtered[keyword].mean()
                st.metric(
                    "🇻🇳 Trung bình VN",
                    f"{avg_vn:.1f}",
                    help="Mức độ quan tâm trung bình tại Việt Nam"
                )
            
            with col2:
                st.metric(
                    "🌐 Trung bình Toàn cầu",
                    f"{avg_ww:.1f}",
                    help="Mức độ quan tâm trung bình toàn cầu"
                )
            
            with col3:
                diff = avg_vn - avg_ww
                diff_pct = ((avg_vn / avg_ww) - 1) * 100 if avg_ww > 0 else 0
                st.metric(
                    "📊 Chênh lệch",
                    f"{diff:+.1f}",
                    delta=f"{diff_pct:+.1f}%",
                    help="Mức chênh lệch VN so với toàn cầu"
                )
            
            # Biểu đồ so sánh
            fig_compare = go.Figure()
            
            fig_compare.add_trace(go.Scatter(
                x=df_vn_filtered['Week'],
                y=df_vn_filtered[keyword],
                mode='lines+markers',
                name=f'{keyword} - Việt Nam 🇻🇳',
                line=dict(color='#e63946', width=2),
                marker=dict(size=4)
            ))
            
            fig_compare.add_trace(go.Scatter(
                x=df_ww_filtered['Week'],
                y=df_ww_filtered[keyword],
                mode='lines+markers',
                name=f'{keyword} - Toàn cầu 🌐',
                line=dict(color='#457b9d', width=2),
                marker=dict(size=4)
            ))
            
            fig_compare.update_layout(
                title=f"So sánh {keyword}: Việt Nam vs Toàn cầu",
                xaxis_title="Thời gian",
                yaxis_title="Chỉ số Quan tâm (0-100)",
                hovermode='x unified',
                template='plotly_white',
                height=400,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            
            st.plotly_chart(fig_compare, use_container_width=True)
            st.markdown("---")
        
        # Bảng tổng hợp so sánh
        st.markdown("### 📊 Bảng Tổng hợp So sánh")
        comparison_data = []
        for keyword in selected_keywords:
            avg_vn = df_vn_filtered[keyword].mean()
            avg_ww = df_ww_filtered[keyword].mean()
            max_vn = df_vn_filtered[keyword].max()
            max_ww = df_ww_filtered[keyword].max()
            current_vn = df_vn_filtered[keyword].iloc[-1] if len(df_vn_filtered) > 0 else 0
            current_ww = df_ww_filtered[keyword].iloc[-1] if len(df_ww_filtered) > 0 else 0
            
            comparison_data.append({
                'Từ khóa': keyword,
                '🇻🇳 VN Hiện tại': f"{current_vn:.1f}",
                '🌐 WW Hiện tại': f"{current_ww:.1f}",
                '🇻🇳 VN Trung bình': f"{avg_vn:.1f}",
                '🌐 WW Trung bình': f"{avg_ww:.1f}",
                '🇻🇳 VN Đỉnh': f"{max_vn:.1f}",
                '🌐 WW Đỉnh': f"{max_ww:.1f}",
                'Chênh lệch (%)': f"{((avg_vn/avg_ww)-1)*100:+.1f}%" if avg_ww > 0 else "N/A"
            })
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, use_container_width=True)
        
    else:
        st.error("❌ Dữ liệu Việt Nam không khả dụng để so sánh!")

with tab5:
    st.markdown(f"## 📋 Dữ liệu Thô - {region_emoji} {region_label}")
    
    if is_vn_mode:
        st.markdown("### 📊 Dữ liệu So sánh (multiTimeline_Compare_VN.csv)")
    else:
        st.markdown("### 📊 Dữ liệu So sánh (Compare_WW.csv)")
    st.caption("So sánh mức độ quan tâm tương đối giữa các keyword")
    st.dataframe(
        df_filtered_compare[['Week'] + selected_keywords],
        width='stretch',
        height=300
    )
    
    st.markdown("### 📊 Dữ liệu Phân tích Nội tại (Individual Files)")
    st.caption("Dữ liệu từ file riêng lẻ - mỗi keyword chuẩn hóa độc lập")
    st.dataframe(
        df_filtered_single[['Week'] + selected_keywords],
        width='stretch',
        height=300
    )
    
    # Download buttons
    col1, col2 = st.columns(2)
    with col1:
        csv1 = df_filtered_compare[['Week'] + selected_keywords].to_csv(index=False)
        st.download_button(
            label=f"📥 Tải xuống Compare Data {region_label} (CSV)",
            data=csv1,
            file_name=f"compare_data_{region_label.lower()}_filtered.csv",
            mime="text/csv"
        )
    
    with col2:
        csv2 = df_filtered_single[['Week'] + selected_keywords].to_csv(index=False)
        st.download_button(
            label=f"📥 Tải xuống Single Data {region_label} (CSV)",
            data=csv2,
            file_name=f"single_data_{region_label.lower()}_filtered.csv",
            mime="text/csv"
        )

# ====== FOOTER ======
st.markdown("---")
st.markdown("📊 **Dashboard xây dựng với Streamlit** | Dữ liệu từ Google Trends")
st.caption("💡 Logic: Compare = So sánh tuyệt đối | Individual Files = Phân tích nội tại | R² ≥ 0.7 = Tin cậy cao | 🇻🇳 VN + 🌐 WW")
