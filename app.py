import streamlit as st
import pandas as pd
import os
import base64
from dotenv import load_dotenv
from groq import Groq
from fpdf import FPDF
import plotly.express as px

# Load environment variables
load_dotenv()

# Initialize Groq Client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# --- PDF GENERATION HELPERS ---
def create_pdf(analysis_text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="E-commerce Growth Strategy Report", ln=True, align='C')
    pdf.ln(10)
    pdf.set_font("Arial", size=12)
    clean_text = analysis_text.replace('*', '').replace('#', '').encode('latin-1', 'ignore').decode('latin-1')
    pdf.multi_cell(0, 10, txt=clean_text)
    return pdf.output(dest='S').encode('latin-1')

def get_binary_file_downloader_html(bin_file, file_label='File'):
    bin_str = base64.b64encode(bin_file).decode()
    href = f'<a href="data:application/octet-stream;base64,{bin_str}" download="{file_label}.pdf" style="text-decoration:none;"><button style="background-color:#4CAF50; color:white; padding:12px 24px; border:none; border-radius:8px; cursor:pointer; font-weight:bold; width:100%;">📥 Download {file_label} PDF Report</button></a>'
    return href

# --- STREAMLIT UI SETUP ---
st.set_page_config(page_title="AI E-com Strategist Pro", layout="wide", page_icon="📈")

st.title("📈 AI E-commerce Growth Strategist (Pro)")
st.markdown("---")

# Sidebar
st.sidebar.header("📁 Data Input")
uploaded_file = st.sidebar.file_uploader("Upload Shopify Orders CSV", type="csv")
st.sidebar.markdown("---")
st.sidebar.write("Developed by Himanshu | AI Freelancer")

if uploaded_file is not None:
    # Read Data
    df_raw = pd.read_csv(uploaded_file)
    
    # --- SCALABILITY LAYER (Optimization) ---
    row_count = len(df_raw)
    MAX_ROWS = 10000
    
    if row_count > MAX_ROWS:
        st.warning(f"⚠️ Large dataset detected ({row_count} rows). Optimizing for speed by analyzing the most recent {MAX_ROWS} records.")
        # Assuming higher index means more recent, or sort by date if column exists
        df = df_raw.tail(MAX_ROWS).copy()
    else:
        df = df_raw.copy()

    # Pre-processing
    df['Date'] = pd.to_datetime(df['Date'])
    df = df.sort_values('Date')
    
    # --- METRICS CALCULATIONS ---
    total_revenue = df['Total_Sales'].sum()
    unique_customers = df['Customer_ID'].nunique()
    avg_order_value = total_revenue / len(df)
    customer_counts = df['Customer_ID'].value_counts()
    repeat_rate = (customer_counts > 1).sum() / unique_customers * 100

    # UI Metrics
    st.subheader("📊 Performance Overview")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Revenue", f"${total_revenue:,.2f}")
    m2.metric("Unique Customers", unique_customers)
    m3.metric("Avg Order Value", f"${avg_order_value:,.2f}")
    m4.metric("Repeat Rate", f"{repeat_rate:.1f}%")

    # --- FEATURE 1: VISUALIZATIONS (With Spinner) ---
    st.markdown("---")
    with st.spinner("Generating visual analytics..."):
        viz_container = st.container()
        with viz_container:
            c1, c2 = st.columns(2)
            with c1:
                st.subheader("📅 Sales Trend")
                daily_sales = df.groupby('Date')['Total_Sales'].sum().reset_index()
                fig_line = px.line(daily_sales, x='Date', y='Total_Sales', title='Revenue Over Time')
                st.plotly_chart(fig_line, use_container_width=True)
            with c2:
                st.subheader("📦 Revenue by Product")
                product_sales = df.groupby('Product')['Total_Sales'].sum().reset_index()
                fig_bar = px.bar(product_sales, x='Product', y='Total_Sales', color='Total_Sales', title='Top Selling Items')
                st.plotly_chart(fig_bar, use_container_width=True)

    # --- FEATURE 2: CUSTOMER SEGMENTATION ---
    st.markdown("---")
    st.subheader("🎯 Customer Segmentation")
    # Using a robust calculation for VIPs (Top 10% of spenders)
    customer_spending = df.groupby('Customer_ID')['Total_Sales'].sum().reset_index()
    vip_threshold = customer_spending['Total_Sales'].quantile(0.9) # Top 10%
    vips = customer_spending[customer_spending['Total_Sales'] >= vip_threshold]
    
    col_a, col_b = st.columns([1, 2])
    with col_a:
        st.success(f"💎 Identified {len(vips)} VIP Customers")
        st.write(f"Customers spending above ${vip_threshold:,.2f} are prioritized.")
    with col_b:
        with st.expander("View VIP Customer List"):
            st.dataframe(vips.sort_values('Total_Sales', ascending=False), use_container_width=True)

    # --- FEATURE 3: AI BRAIN ---
    st.markdown("---")
    st.subheader("💡 AI Growth Strategy")
    
    if st.button("Generate Strategy Report"):
        with st.spinner("AI is analyzing charts and patterns..."):
            # Provide context if data was truncated
            data_context = "analyzed full dataset" if row_count <= MAX_ROWS else f"analyzed most recent {MAX_ROWS} rows"
            
            prompt = f"""
            Analyze these metrics for an e-commerce store ({data_context}):
            - Revenue: ${total_revenue:,.2f}
            - Repeat Rate: {repeat_rate:.1f}%
            - Top Products: {product_sales.to_dict()}
            - VIP Customers Count: {len(vips)}
            
            Provide:
            1. A clear trend analysis.
            2. Three specific marketing strategies to increase Repeat Rate.
            3. A strategy to convert regular customers into VIPs.
            
            IMPORTANT: Use plain text only. No special characters or emojis.
            """

            try:
                chat_completion = client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model="llama-3.1-8b-instant",
                )
                analysis_result = chat_completion.choices[0].message.content
                st.info(analysis_result)
                
                # PDF Export
                pdf_bytes = create_pdf(analysis_result)
                st.markdown(get_binary_file_downloader_html(pdf_bytes, 'Growth_Strategy_Report'), unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"AI Error: {e}")

else:
    st.info("👋 Upload your Shopify CSV in the sidebar to generate visual insights and an AI strategy.")
    st.markdown("### Feature Preview:")
    preview_col1, preview_col2 = st.columns(2)
    with preview_col1:
        st.code("📈 Sales Trend Charts\n📦 Product Revenue Bar Charts", language="markdown")
    with preview_col2:
        st.code("💎 VIP Customer Identification\n🤖 AI Growth Strategy Report", language="markdown")

if uploaded_file is not None:
    with st.expander("🔍 View Data Used for Analysis"):
        st.dataframe(df, use_container_width=True)