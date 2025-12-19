import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

# 设置页面配置
st.set_page_config(
    page_title="数字化转型指数分析平台",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 标题
st.title("📈 数字化转型指数分析平台")

# 侧边栏
st.sidebar.header("数据筛选")

# 加载数据
@st.cache_data

def load_data():
    df = pd.read_excel('合并后的数据.xlsx')
    return df

df = load_data()

# 数据概况
st.subheader("📊 数据概况")
col1, col2, col3, col4 = st.columns(4)
col1.metric("企业数量", df["企业名称"].nunique())
col2.metric("年份范围", f"{df['年份'].min()} - {df['年份'].max()}")
col3.metric("数据总量", f"{len(df):,} 条")
col4.metric("行业数量", df["行业名称"].nunique())

# 筛选条件
st.sidebar.subheader("年份筛选")
year_min, year_max = df['年份'].min(), df['年份'].max()
selected_years = st.sidebar.slider(
    "选择年份范围",
    min_value=int(year_min),
    max_value=int(year_max),
    value=(int(year_min), int(year_max))
)

st.sidebar.subheader("行业筛选")
all_industries = df["行业名称"].dropna().unique().tolist()
all_industries.sort()
selected_industries = st.sidebar.multiselect(
    "选择行业",
    all_industries,
    default=all_industries[:3] if len(all_industries) > 3 else all_industries
)

st.sidebar.subheader("数字化转型指数筛选")
index_min, index_max = df['数字化转型指数'].min(), df['数字化转型指数'].max()
selected_index = st.sidebar.slider(
    "选择数字化转型指数范围",
    min_value=int(index_min),
    max_value=int(index_max),
    value=(int(index_min), int(index_max))
)

st.sidebar.subheader("企业搜索")
search_company = st.sidebar.text_input("输入企业名称或股票代码")

# 应用筛选条件
filtered_df = df[(
    (df['年份'] >= selected_years[0]) & 
    (df['年份'] <= selected_years[1]) &
    (df['数字化转型指数'] >= selected_index[0]) & 
    (df['数字化转型指数'] <= selected_index[1])
)]

if selected_industries:
    filtered_df = filtered_df[filtered_df['行业名称'].isin(selected_industries)]

if search_company:
    filtered_df = filtered_df[
        (filtered_df['企业名称'].str.contains(search_company, case=False)) |
        (filtered_df['股票代码'].astype(str).str.contains(search_company))
    ]

# 数据展示
tab1, tab2, tab3 = st.tabs(["数据表格", "趋势分析", "行业分析"])

with tab1:
    st.subheader("📋 数据表格")
    st.dataframe(filtered_df, use_container_width=True, height=600)
    
    # 数据导出
    csv = filtered_df.to_csv(index=False, encoding='utf-8-sig')
    st.download_button(
        label="💾 导出CSV文件",
        data=csv,
        file_name="数字化转型指数数据.csv",
        mime="text/csv"
    )

with tab2:
    st.subheader("📈 趋势分析")
    
    # 年份-指数趋势图
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 年度平均数字化转型指数")
        yearly_avg = filtered_df.groupby('年份')['数字化转型指数'].mean().reset_index()
        fig1 = px.line(yearly_avg, x='年份', y='数字化转型指数', markers=True, title="年度平均数字化转型指数趋势")
        fig1.update_layout(xaxis_title="年份", yaxis_title="平均数字化转型指数")
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        st.markdown("### 年度企业数量变化")
        yearly_count = filtered_df.groupby('年份')['企业名称'].nunique().reset_index()
        fig2 = px.bar(yearly_count, x='年份', y='企业名称', title="年度样本企业数量变化")
        fig2.update_layout(xaxis_title="年份", yaxis_title="企业数量")
        st.plotly_chart(fig2, use_container_width=True)
    
    # 行业-年份趋势图
    st.markdown("### 各行业年度平均数字化转型指数")
    industry_yearly = filtered_df.groupby(['年份', '行业名称'])['数字化转型指数'].mean().reset_index()
    fig3 = px.line(industry_yearly, x='年份', y='数字化转型指数', color='行业名称', title="各行业年度平均数字化转型指数趋势")
    fig3.update_layout(xaxis_title="年份", yaxis_title="平均数字化转型指数", legend_title="行业名称")
    st.plotly_chart(fig3, use_container_width=True)

with tab3:
    st.subheader("🏢 行业分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 行业数字化转型指数排名")
        industry_avg = filtered_df.groupby('行业名称')['数字化转型指数'].mean().reset_index()
        industry_avg = industry_avg.sort_values('数字化转型指数', ascending=False)
        fig4 = px.bar(industry_avg.head(10), x='数字化转型指数', y='行业名称', orientation='h', title="数字化转型指数Top 10行业")
        fig4.update_layout(xaxis_title="平均数字化转型指数", yaxis_title="行业名称")
        st.plotly_chart(fig4, use_container_width=True)
    
    with col2:
        st.markdown("### 行业企业数量分布")
        industry_count = filtered_df.groupby('行业名称')['企业名称'].nunique().reset_index()
        industry_count = industry_count.sort_values('企业名称', ascending=False)
        fig5 = px.pie(industry_count.head(10), values='企业名称', names='行业名称', title="企业数量分布Top 10行业")
        st.plotly_chart(fig5, use_container_width=True)
    
    # 行业-指数分布
    st.markdown("### 各行业数字化转型指数分布")
    fig6 = px.box(filtered_df, x='数字化转型指数', y='行业名称', title="各行业数字化转型指数分布")
    fig6.update_layout(xaxis_title="数字化转型指数", yaxis_title="行业名称")
    st.plotly_chart(fig6, use_container_width=True)

# 企业详细信息
st.subheader("🔍 企业详细信息")
selected_company = st.selectbox(
    "选择企业查看详细信息",
    filtered_df["企业名称"].unique().tolist()
)

if selected_company:
    company_data = filtered_df[filtered_df["企业名称"] == selected_company]
    st.markdown(f"### {selected_company} ({company_data['股票代码'].iloc[0]})")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 基本信息")
        st.write(f"股票代码: {company_data['股票代码'].iloc[0]}")
        st.write(f"所属行业: {company_data['行业名称'].iloc[0]}")
        st.write(f"行业代码: {company_data['行业代码'].iloc[0]}")
    
    with col2:
        st.markdown("#### 数字化转型指数趋势")
        company_trend = company_data.sort_values('年份')[['年份', '数字化转型指数']]
        fig7 = px.line(company_trend, x='年份', y='数字化转型指数', markers=True, title=f"{selected_company} 数字化转型指数趋势")
        fig7.update_layout(xaxis_title="年份", yaxis_title="数字化转型指数")
        st.plotly_chart(fig7, use_container_width=True)

# 页脚
st.markdown("---")
st.markdown("📱 数字化转型指数分析平台 - 基于Streamlit构建")
