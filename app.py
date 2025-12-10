import streamlit as st
import pandas as pd

# 1. Configuration & Constant (The Business Logic)
st.set_page_config(
    page_title="Spacebro - Emissions Scanner",
    page_icon="🌍",
    layout="wide",
)

# Faktor Emisi & Konversi
USD_IDR_RATE = 16500 # Contoh nilai tukar USD ke IDR
GRID_FACTOR_INDONESIA = 1.6 # Faktor Grid Listrik (Adjust)
INEFFICIENCY_FACTOR = 1.2 # Faktor Mesin Tua/UKM (Adjust)

# Anchor Data: Intensitas Emisi Global (tCO2e per USD Revenue)
# Ini dummy data yang disederhanakan untuk MVP
INDUSTRY_ANCHORS = {
    "Manufaktur (Tekstil/Garmen)" : {"scope1": 0.00005, "scope2": 0.00004},
    "Logistik & Transportasi": {"scope1": 0.00008, "scope2": 0.00001},
    "F&B (Makanan/Minuman)": {"scope1": 0.00003, "scope2": 0.00005},
    "Jasa & Perdagangan Umum": {"scope1": 0.00001, "scope2": 0.00002},
}

# 2. FUNGSI KALKULASI (The Algorithm)
def calculate_emissions(revenue_idr, industry_type):
    """
    Menghitung emisi dengan logika Anchor & Adjust.
    """
    # Step 1: Convert Revenue
    revenue_usd = revenue_idr / USD_IDR_RATE
    
    # Step 2: Anchor (Global Data)
    factors = INDUSTRY_ANCHORS[industry_type]
    base_scope1 = revenue_usd * factors["scope1"]
    base_scope2 = revenue_usd * factors["scope2"]
    
    # Step 3: Adjust (Lokal Faktor)
    # Adjust Scope 2 karena listrik Indonesia lebih 'kotor' (batu bara)
    adjusted_scope2 = base_scope2 * GRID_FACTOR_INDONESIA
    
    # Total sementara
    total_raw = base_scope1 + adjusted_scope2
    
    # Adjust Total karena inefisiensi operasional UKM
    final_total = total_raw * INEFFICIENCY_FACTOR
    
    # Kembalikan dictionary hasil agar mudah diakses
    return {
        "scope1": base_scope1 * INEFFICIENCY_FACTOR, # Asumsi inefisiensi kena ke semua scope
        "scope2": adjusted_scope2 * INEFFICIENCY_FACTOR,
        "total": final_total,
        "revenue_usd": revenue_usd
    }
    
# 3. STREAMLIT UI (The Interface)
# ===============================

# --- Sidebar ---
with st.sidebar:
    st.title("🚀 Spacebro")
    st.caption("Tech-Enabled ESG Consulting")
    st.markdown("---")
    st.info(
        """
        **Tentang Scanner Ini:**
        Menggunakan metode *Anchor & Adjust* untuk mengestimasi emisi supplier
        berdasarkan pendapatan dan sektor industri.
        """
    )
    
# Container Input yang rapi
with st.container(border=True):
    st.subheader("📝 Data Supplier")
    col1, col2 = st.columns(2)
    
    with col1:
        supplier_name = st.text_input("Nama Perusahaan / Supplier", placeholder="Contoh: CV. Maju Bersama")
        industry = st.selectbox("Tipe Industri", options=list(INDUSTRY_ANCHORS.keys()))
        
    with col2:
        # Input angka dengan format Rupiah
        revenue_input = st.number_input(
            "Revenue Tahunan (IDR)", 
            min_value=0, 
            value=1000000000,
            step=10000000, 
            help="Pendapatan kotor tahunan dalam Rupiah"
        )
        st.caption(f"Estimasi dalam USD: ${revenue_input / USD_IDR_RATE:,.2f}")
    # Tombol Action
    scan_btn = st.button("🔍 Scan Emissions", type="primary", use_container_width=True)
    
# --- Output Section ---
if scan_btn:
    # Jalankan kalkulasi
    results = calculate_emissions(revenue_input, industry)
    
    st.markdown("---")
    st.subheader(f"📊 Hasil Analisis: {supplier_name if supplier_name else 'Supplier'}")
    
    # Tampilan Metric Cards (Vibes Canggih)
    m_col1, m_col2, m_col3 = st.columns(3)
    
    with m_col1:
        st.metric(
            label="Total Estimasi (tCO2e)", 
            value=f"{results['total']:.2f}",
            delta="High Confidence" if results['total'] < 100 else "High Emission Risk",
            delta_color="inverse"
        )
        
    with m_col2:
        st.metric(
            label="Scope 1 (Direct)", 
            value=f"{results['scope1']:.2f}",
            help="Emisi langsung dari pembakaran bahan bakar"
        )
        
    with m_col3:
        st.metric(
            label="Scope 2 (Electricity - Adjusted)", 
            value=f"{results['scope2']:.2f}",
            help="Emisi listrik (sudah disesuaikan dengan Grid Factor Indonesia)"
        )

    # Visualisasi Sederhana (Bar Chart)
    st.markdown("### Breakdown Emisi")
    chart_data = pd.DataFrame({
        "Kategori": ["Scope 1", "Scope 2"],
        "Emisi (tCO2e)": [results['scope1'], results['scope2']]
    })
    st.bar_chart(chart_data, x="Kategori", y="Emisi (tCO2e)", color=["#FF4B4B"])

    # Insight Box
    st.success(
        f"""
        **Insight Spacebro:**
        Supplier ini memiliki estimasi emisi **{results['total']:.2f} tCO2e/tahun**. 
        Faktor pengali Grid Listrik (1.6x) dan Inefisiensi UKM (1.2x) telah diterapkan.
        """
    )