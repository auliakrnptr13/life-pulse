import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(
    page_title="LifePulse | Dashboard Aktuaria",
    page_icon="💗",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #ffb3ba 0%, #8fdc8f 100%);
    }
    .stSidebar {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        margin: 10px;
    }
    .main > div {
        background: rgba(255, 255, 255, 0.85);
        border-radius: 25px;
        padding: 20px;
        margin: 10px;
    }
    .stButton > button {
        background: linear-gradient(135deg, #ff6e61, #8fdc8f);
        color: white;
        border: none;
        border-radius: 30px;
        padding: 10px 25px;
        font-weight: bold;
    }
    h1, h2, h3 {
        color: #1a1a2e !important;
    }
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, rgba(255,179,186,0.8), rgba(143,220,143,0.8));
        border-radius: 20px;
        padding: 15px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255,255,255,0.5);
        border-radius: 20px;
        padding: 5px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 30px;
        padding: 10px 20px;
        font-weight: bold;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #ff6e61, #8fdc8f);
        color: white;
    }
    .premium-badge {
        background: linear-gradient(135deg, #ff6e61, #8fdc8f);
        color: white;
        padding: 5px 15px;
        border-radius: 50px;
        font-size: 12px;
        font-weight: bold;
        display: inline-block;
    }
    .login-info {
        background: rgba(255,255,255,0.5);
        border-radius: 10px;
        padding: 10px;
        text-align: center;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

st.sidebar.image("https://img.icons8.com/fluency/96/heart-health.png", width=80)
st.sidebar.title("💗 LifePulse")

if 'users' not in st.session_state:
    st.session_state.users = {
        "user1": {"password": "123", "name": "Pengguna Satu", "email": "user1@example.com"},
        "user2": {"password": "456", "name": "Pengguna Dua", "email": "user2@example.com"}
    }

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.user_name = ""

def register_user(username, password, name, email):
    if username in st.session_state.users:
        return False, "Username sudah terdaftar!"
    st.session_state.users[username] = {"password": password, "name": name, "email": email}
    return True, "Registrasi berhasil! Silakan login."

with st.sidebar:
    if not st.session_state.logged_in:
        tab_login, tab_register = st.tabs(["🔐 Login", "📝 Registrasi"])
        with tab_login:
            login_username = st.text_input("Username", key="login_user", placeholder="user1")
            login_password = st.text_input("Password", type="password", key="login_pass", placeholder="123")
            if st.button("Login", use_container_width=True):
                if login_username in st.session_state.users and st.session_state.users[login_username]["password"] == login_password:
                    st.session_state.logged_in = True
                    st.session_state.username = login_username
                    st.session_state.user_name = st.session_state.users[login_username]["name"]
                    st.rerun()
                else:
                    st.error("❌ Username atau password salah!")
        with tab_register:
            reg_username = st.text_input("Username Baru", key="reg_user", placeholder="userbaru")
            reg_password = st.text_input("Password Baru", type="password", key="reg_pass", placeholder="****")
            reg_name = st.text_input("Nama Lengkap", key="reg_name", placeholder="Budi Santoso")
            reg_email = st.text_input("Email", key="reg_email", placeholder="budi@email.com")
            if st.button("Daftar", use_container_width=True):
                if reg_username and reg_password and reg_name:
                    success, msg = register_user(reg_username, reg_password, reg_name, reg_email)
                    if success:
                        st.success(msg)
                        st.info("Silakan login dengan akun baru Anda!")
                    else:
                        st.error(msg)
                else:
                    st.warning("Harap isi semua field!")
        st.caption("📝 **Demo Akun:** user1 / 123")
    else:
        st.success(f"✅ Selamat datang, **{st.session_state.user_name}**!")
        st.caption(f"👤 {st.session_state.username}")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption("💗 LifePulse v2.0")
st.sidebar.caption("Matematika Aktuaria")

@st.cache_data
def load_mortality_data():
    ages = list(range(0, 101))
    qx = []
    for age in ages:
        if age < 1: q = 0.025
        elif age < 5: q = 0.003
        elif age < 10: q = 0.0015
        elif age < 20: q = 0.0018
        elif age < 30: q = 0.0022
        elif age < 40: q = 0.0030
        elif age < 50: q = 0.0050
        elif age < 60: q = 0.0085
        elif age < 70: q = 0.0160
        elif age < 80: q = 0.0420
        elif age < 90: q = 0.1050
        else: q = 0.2200
        qx.append(q)
    lx = [100000]
    for i in range(1, len(ages)):
        lx.append(lx[i-1] * (1 - qx[i-1]))
    return pd.DataFrame({'Age': ages, 'qx': qx, 'lx': lx})

df_mortality = load_mortality_data()

def calculate_life_expectancy(age, gender='Female'):
    if age > 100: return 0
    df_filtered = df_mortality[df_mortality['Age'] >= age]
    if len(df_filtered) == 0: return 0
    total = df_filtered['lx'].sum()
    lx_age = df_mortality[df_mortality['Age'] == age]['lx'].values
    if len(lx_age) == 0 or lx_age[0] == 0: return 0
    life_exp = total / lx_age[0]
    life_exp += 2.5 if gender == 'Female' else -1.5
    return round(life_exp, 1)

def calculate_survival_probability(age, years, gender='Female'):
    if age > 100 or years <= 0: return 0
    future_age = min(age + years, 100)
    current_lx = df_mortality[df_mortality['Age'] == age]['lx'].values
    future_lx = df_mortality[df_mortality['Age'] == future_age]['lx'].values
    if len(current_lx) == 0 or len(future_lx) == 0 or current_lx[0] == 0: return 0
    prob = future_lx[0] / current_lx[0]
    if gender == 'Female':
        prob = min(1.0, prob * 1.05)
    else:
        prob = prob * 0.98
    return round(prob * 100, 2)

def calculate_death_probability(age, years, gender='Female'):
    return round((1 - calculate_survival_probability(age, years, gender) / 100) * 100, 2)

def calculate_insurance_premium(age, coverage, term, gender='Female'):
    rate = 0.05
    nsp = 0
    for t in range(1, term + 1):
        prob_death = calculate_death_probability(age, t, gender) / 100
        discount = (1 / (1 + rate)) ** t
        nsp += coverage * prob_death * discount
    return int(nsp / term) if term > 0 else int(nsp)

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.title("💗 LifePulse 💚")
    st.caption("Merasa Denyut Kehidupan | Dashboard Aktuaria Interaktif")
st.markdown("---")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🧮 Kalkulator Asuransi",
    "📊 Dashboard Mortalitas",
    "📈 Proyeksi Masa Depan",
    "🏆 Komparasi Asuransi",
    "💗 Tentang LifePulse"
])

with tab1:
    st.subheader("🧮 Kalkulator Premi Asuransi Jiwa")
    st.caption("✨ Fitur GRATIS - Bisa digunakan tanpa login")
    
    col1, col2 = st.columns(2)
    with col1:
        usia = st.number_input("Usia (Tahun)", 0, 100, 30, key="usia_kalkulator")
        gender = st.selectbox("Jenis Kelamin", ["Perempuan", "Laki-laki"], key="gender_kalkulator")
        gender_en = "Female" if gender == "Perempuan" else "Male"
    with col2:
        coverage = st.number_input("Pertanggungan (Rp)", 10000000, 1000000000, 500000000, step=50000000, key="coverage")
        masa = st.slider("Masa Perlindungan (Tahun)", 1, 30, 20, key="masa")
        frekuensi = st.selectbox("Frekuensi", ["Tahunan", "Bulanan"], key="frekuensi")
    
    annual = calculate_insurance_premium(usia, coverage, masa, gender_en)
    monthly = int(annual / 12)
    display = f"Rp {annual:,}" if frekuensi == "Tahunan" else f"Rp {monthly:,}"
    
    st.markdown("---")
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #ffb3ba, #8fdc8f); padding: 30px; border-radius: 25px; text-align: center;">
        <h1 style="margin: 0;">{display}</h1>
        <p>per {frekuensi.lower()}</p>
    </div>
    """, unsafe_allow_html=True)
    
    ages_compare = list(range(20, 61, 5))
    premiums = [calculate_insurance_premium(a, coverage, 20, gender_en) for a in ages_compare]
    fig = px.bar(x=ages_compare, y=premiums, labels={'x': 'Usia', 'y': 'Premi Tahunan'},
                 title='Perbandingan Premi Berdasarkan Usia', color=premiums,
                 color_continuous_scale=['#8fdc8f', '#ffb3ba', '#ff6e61'])
    fig.update_layout(plot_bgcolor='rgba(255,255,255,0.5)', paper_bgcolor='rgba(255,255,255,0.5)')
    st.plotly_chart(fig, use_container_width=True)
    st.caption("💡 Semakin tua usia, semakin tinggi premi karena risiko kematian meningkat.")

with tab2:
    if not st.session_state.logged_in:
        st.warning("🔒 Fitur Premium - Silakan login untuk mengakses Dashboard Mortalitas")
        st.info("📝 **Demo Login:** user1 / 123")
    else:
        st.subheader("📊 Dashboard Mortalitas Indonesia")
        st.markdown('<span class="premium-badge">✨ PREMIUM FEATURE</span>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            age = st.slider("Pilih Usia", 0, 100, 30, key="age_dash")
            gender = st.radio("Jenis Kelamin", ["Perempuan", "Laki-laki"], horizontal=True, key="gender_dash")
            gender_en = "Female" if gender == "Perempuan" else "Male"
        with col2:
            le = calculate_life_expectancy(age, gender_en)
            surv10 = calculate_survival_probability(age, 10, gender_en)
            surv20 = calculate_survival_probability(age, 20, gender_en)
            death10 = calculate_death_probability(age, 10, gender_en)
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("📅 Harapan Hidup Tersisa", f"{le} tahun")
                st.metric("🟢 Hidup 10 Tahun", f"{surv10}%")
            with col_b:
                st.metric("🔴 Meninggal 10 Tahun", f"{death10}%")
                st.metric("🟢 Hidup 20 Tahun", f"{surv20}%")
        
        col1, col2 = st.columns(2)
        with col1:
            fig_qx = px.line(df_mortality, x='Age', y='qx', title='Probabilitas Kematian per Usia', line_shape='spline')
            fig_qx.update_traces(line_color='#ff6e61', line_width=3)
            fig_qx.add_vline(x=age, line_dash="dash", line_color="#8fdc8f")
            fig_qx.update_layout(plot_bgcolor='rgba(255,255,255,0.5)', paper_bgcolor='rgba(255,255,255,0.5)')
            st.plotly_chart(fig_qx, use_container_width=True)
        with col2:
            fig_lx = px.line(df_mortality, x='Age', y='lx', title='Populasi Bertahan Hidup', line_shape='spline')
            fig_lx.update_traces(line_color='#8fdc8f', line_width=3, fill='tozeroy')
            fig_lx.add_vline(x=age, line_dash="dash", line_color="#ffb3ba")
            fig_lx.update_layout(plot_bgcolor='rgba(255,255,255,0.5)', paper_bgcolor='rgba(255,255,255,0.5)')
            st.plotly_chart(fig_lx, use_container_width=True)

with tab3:
    if not st.session_state.logged_in:
        st.warning("🔒 Fitur Premium - Silakan login untuk mengakses Proyeksi Masa Depan")
        st.info("📝 **Demo Login:** user1 / 123")
    else:
        st.subheader("📈 Proyeksi Mortalitas Masa Depan")
        st.markdown('<span class="premium-badge">✨ PREMIUM FEATURE</span>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            years = st.slider("Proyeksi (tahun ke depan)", 5, 50, 20, key="proj_years")
        with col2:
            scenario = st.selectbox("Skenario", ["Normal (Tren Saat Ini)", "Optimis (Kesehatan Membaik)", "Pesimis (Krisis Kesehatan)"], key="scenario")
        
        if scenario == "Optimis (Kesehatan Membaik)":
            factor = 0.82
            color = "#8fdc8f"
        elif scenario == "Pesimis (Krisis Kesehatan)":
            factor = 1.18
            color = "#ff6e61"
        else:
            factor = 1.0
            color = "#ffb3ba"
        
        ages = list(range(101))
        qx_proj = [min(0.5, q * (factor ** (years / 50))) for q in df_mortality['qx']]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=ages, y=df_mortality['qx'], mode='lines', name='Saat Ini', line=dict(color='#ffb3ba', width=3)))
        fig.add_trace(go.Scatter(x=ages, y=qx_proj, mode='lines', name=f'{years} Tahun Lagi', line=dict(color=color, width=3, dash='dash')))
        fig.update_layout(title='Proyeksi Risiko Kematian', xaxis_title='Usia (Tahun)', yaxis_title='Probabilitas Kematian',
                         plot_bgcolor='rgba(255,255,255,0.5)', paper_bgcolor='rgba(255,255,255,0.5)')
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"📊 **Skenario:** {scenario} | **Proyeksi:** {years} tahun ke depan")

with tab4:
    if not st.session_state.logged_in:
        st.warning("🔒 Fitur Premium - Silakan login untuk mengakses Komparasi Asuransi")
        st.info("📝 **Demo Login:** user1 / 123")
    else:
        st.subheader("🏆 Perbandingan Produk Asuransi & Rekomendasi")
        st.markdown('<span class="premium-badge">✨ REKOMENDASI PERSONAL</span>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            usia_komp = st.number_input("Usia (Tahun)", 18, 70, 35, key="usia_komp")
            penghasilan = st.number_input("Penghasilan Bulanan (Rp)", 1000000, 100000000, 10000000, key="penghasilan")
            tanggungan = st.number_input("Jumlah Tanggungan Keluarga", 0, 10, 2, key="tanggungan")
        with col2:
            perusahaan1 = st.selectbox("Perusahaan 1", ["LifeInsure", "Sejahtera", "Mandiri Jiwa", "Amanah"], key="p1")
            perusahaan2 = st.selectbox("Perusahaan 2", ["LifeInsure", "Sejahtera", "Mandiri Jiwa", "Amanah"], index=1, key="p2")
        
        faktor = {"LifeInsure": 1.0, "Sejahtera": 0.92, "Mandiri Jiwa": 1.15, "Amanah": 1.08}
        kebutuhan = (penghasilan * 12 * 10) + (tanggungan * 100000000)
        dasar = calculate_insurance_premium(usia_komp, kebutuhan, 20, "Male")
        premi1 = int(dasar * faktor[perusahaan1])
        premi2 = int(dasar * faktor[perusahaan2])
        
        st.markdown("---")
        st.info(f"📊 **Kebutuhan Asuransi Ideal Anda:** Rp {kebutuhan:,.0f}")
        st.caption("*(Dihitung dengan rumus: 10x Pendapatan Tahunan + (Tanggungan × Rp100jt))*")
        
        col1, col2, col3 = st.columns([2, 1.5, 1.5])
        with col1:
            st.markdown("**Kriteria**")
            st.markdown("Uang Pertanggungan")
            st.markdown("Premi Tahunan")
            st.markdown("Premi Bulanan")
        with col2:
            st.markdown(f"**{perusahaan1}**")
            st.markdown(f"Rp {kebutuhan:,.0f}")
            st.markdown(f"Rp {premi1:,}")
            st.markdown(f"Rp {int(premi1/12):,}")
        with col3:
            st.markdown(f"**{perusahaan2}**")
            st.markdown(f"Rp {kebutuhan:,.0f}")
            st.markdown(f"Rp {premi2:,}")
            st.markdown(f"Rp {int(premi2/12):,}")
        
        if premi1 < premi2:
            st.success(f"✅ **REKOMENDASI:** {perusahaan1} lebih cocok untuk Anda! Hemat Rp {premi2 - premi1:,} per tahun")
        elif premi2 < premi1:
            st.success(f"✅ **REKOMENDASI:** {perusahaan2} lebih cocok untuk Anda! Hemat Rp {premi1 - premi2:,} per tahun")
        else:
            st.info("Kedua perusahaan menawarkan harga yang sama.")
        
        fig = go.Figure()
        fig.add_trace(go.Bar(x=[perusahaan1, perusahaan2], y=[premi1, premi2], 
                            marker_color=['#8fdc8f', '#ffb3ba'], 
                            text=[f"Rp {premi1:,}", f"Rp {premi2:,}"], 
                            textposition='auto'))
        fig.update_layout(title='Perbandingan Premi Tahunan', xaxis_title='Perusahaan Asuransi', yaxis_title='Premi Tahunan (Rp)',
                         plot_bgcolor='rgba(255,255,255,0.5)', paper_bgcolor='rgba(255,255,255,0.5)')
        st.plotly_chart(fig, use_container_width=True)

with tab5:
    st.subheader("💗 Tentang LifePulse")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        ### 🎯 Apa Itu LifePulse?
        
        **LifePulse** adalah dashboard aktuaria interaktif yang membantu:
        
        - Menghitung estimasi **premi asuransi jiwa**
        - Memahami **risiko kematian** berdasarkan usia
        - **Membandingkan produk** asuransi dari berbagai perusahaan
        - Mendapatkan **rekomendasi personal** sesuai profil
        
        ### ✨ Fitur Aplikasi
        
        | Fitur | Akses |
        |-------|-------|
        | 🧮 Kalkulator Premi Asuransi | ✅ **GRATIS** |
        | 📊 Dashboard Mortalitas | 🔒 **Login** |
        | 📈 Proyeksi Masa Depan | 🔒 **Login** |
        | 🏆 Komparasi & Rekomendasi | 🔒 **Login** |
        """)
    with col2:
        st.markdown("""
        ### 📊 Sumber Data
        
        - **Tabel Mortalita Simulasi** (berbasis data demografi Indonesia)
        - **Metode Human Life Value** untuk perhitungan kebutuhan asuransi
        - **Tingkat bunga 5%** untuk perhitungan premi
        
        ### 👨‍💻 Teknologi
        
        - Python & Streamlit
        - Plotly untuk visualisasi grafik
        - Pandas untuk manipulasi data
        
        ### 🔐 Akun Demo
        
        | Field | Nilai |
        |-------|-------|
        | Username | `user1` |
        | Password | `123` |
        
        *Atau registrasi akun baru!*
        """)
    
    st.markdown("---")
    st.info("💡 **LifePulse** dibuat untuk memenuhi tugas Matematika Aktuaria. Aplikasi ini menggunakan prinsip aktuaria seperti tabel mortalita, anuitas, dan net single premium.")

st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: #1a1a2e; font-size: 12px;'>💗 LifePulse | Kalkulator Asuransi Gratis + Dashboard Premium | Matematika Aktuaria 💚</p>",
    unsafe_allow_html=True)
