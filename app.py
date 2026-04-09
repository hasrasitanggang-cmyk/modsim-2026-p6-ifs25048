"""
Praktikum 6 — Pemodelan & Simulasi
Simulasi Pembagian Lembar Jawaban Ujian
Streamlit Interactive App
"""

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec


# ─── Konfigurasi halaman ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="ModSim P6 — Simulasi LJK",
    page_icon="📋",
    layout="wide",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-title {
        font-size: 2rem; font-weight: 700;
        color: #1E3A8A; text-align: center; margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1rem; color: #475569;
        text-align: center; margin-bottom: 1.5rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #1E3A8A, #2563EB);
        border-radius: 12px; padding: 16px 20px;
        color: white; text-align: center; margin: 4px;
    }
    .metric-label { font-size: 0.85rem; opacity: 0.85; margin-bottom: 4px; }
    .metric-value { font-size: 1.8rem; font-weight: 700; }
    .metric-unit  { font-size: 0.8rem; opacity: 0.75; }
    .status-pass  { color: #16A34A; font-weight: 600; }
    .status-fail  { color: #DC2626; font-weight: 600; }
    .section-header {
        background: #EFF6FF; border-left: 4px solid #2563EB;
        padding: 8px 14px; border-radius: 0 8px 8px 0;
        font-weight: 600; color: #1E3A8A; margin: 12px 0 8px;
    }
</style>
""", unsafe_allow_html=True)


# ─── Fungsi Simulasi ──────────────────────────────────────────────────────────
def simulasi_pembagian_ljk(N, min_dur=1, max_dur=3, seed=None):
    if seed is not None:
        np.random.seed(seed)

    durasi = np.random.uniform(min_dur, max_dur, N)

    waktu_mulai   = np.zeros(N)
    waktu_selesai = np.zeros(N)

    for i in range(N):
        waktu_mulai[i]   = 0 if i == 0 else waktu_selesai[i - 1]
        waktu_selesai[i] = waktu_mulai[i] + durasi[i]

    detail = pd.DataFrame({
        'Mahasiswa'       : [f'M-{i+1:02d}' for i in range(N)],
        'Durasi (menit)'  : np.round(durasi, 3),
        'Mulai (menit)'   : np.round(waktu_mulai, 3),
        'Selesai (menit)' : np.round(waktu_selesai, 3),
    })

    return {
        'total_waktu' : waktu_selesai[-1],
        'rata_rata'   : np.mean(durasi),
        'durasi'      : durasi,
        'detail'      : detail,
    }


def verifikasi_model(hasil, min_dur, max_dur):
    df  = hasil['detail']
    checks = []

    v1 = ((df['Durasi (menit)'] >= min_dur) & (df['Durasi (menit)'] <= max_dur)).all()
    checks.append(("Durasi dalam rentang Uniform", v1))

    v2_ok = all(
        abs(df['Mulai (menit)'].iloc[i] - df['Selesai (menit)'].iloc[i-1]) < 1e-9
        for i in range(1, len(df))
    )
    checks.append(("Kontinuitas waktu (Mulai[i] = Selesai[i-1])", v2_ok))

    v3 = (abs(df['Selesai (menit)'] - df['Mulai (menit)'] - df['Durasi (menit)']) < 1e-9).all()
    checks.append(("Selesai = Mulai + Durasi", v3))

    v4 = abs(hasil['total_waktu'] - df['Selesai (menit)'].iloc[-1]) < 1e-9
    checks.append(("Total waktu = selesai mahasiswa terakhir", v4))

    v5 = (df['Mulai (menit)'].iloc[1:].values >= df['Selesai (menit)'].iloc[:-1].values - 1e-9).all()
    checks.append(("Tidak ada overlapping pelayanan", v5))

    return checks


# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown('<div class="main-title">📋 Simulasi Pembagian Lembar Jawaban Ujian</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Praktikum 6 — Pemodelan & Simulasi | Verifikasi & Validasi Model</div>', unsafe_allow_html=True)
st.divider()

# ─── Sidebar Parameter ────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Parameter Simulasi")

    N = st.slider("Jumlah Mahasiswa (N)", min_value=5, max_value=100, value=30, step=5)

    st.markdown("**Distribusi Durasi Pelayanan (menit)**")
    col_a, col_b = st.columns(2)
    with col_a:
        min_dur = st.number_input("Min", min_value=0.5, max_value=10.0, value=1.0, step=0.5)
    with col_b:
        max_dur = st.number_input("Max", min_value=1.0, max_value=20.0, value=3.0, step=0.5)

    if min_dur >= max_dur:
        st.error("⚠️ Min harus < Max!")
        st.stop()

    seed_input = st.number_input("Random Seed", min_value=0, max_value=9999, value=42)
    num_runs   = st.slider("Jumlah Run (Multi-Simulasi)", 100, 2000, 500, 100)

    st.divider()
    run_btn = st.button("▶ Jalankan Simulasi", type="primary", use_container_width=True)

# ─── Jalankan simulasi ────────────────────────────────────────────────────────
hasil = simulasi_pembagian_ljk(N, min_dur, max_dur, seed=int(seed_input))
E_T   = (min_dur + max_dur) / 2
total_teoritis = N * E_T
error_pct = abs(hasil['total_waktu'] - total_teoritis) / total_teoritis * 100

# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Hasil Simulasi",
    "✅ Verifikasi",
    "🔍 Validasi",
    "📈 Multi-Run",
    "📋 Data Detail",
])

# ════════════════════════════════════════════
# TAB 1: HASIL SIMULASI
# ════════════════════════════════════════════
with tab1:
    st.markdown('<div class="section-header">🎯 Ringkasan Hasil Simulasi</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Total Waktu Simulasi</div>
            <div class="metric-value">{hasil['total_waktu']:.2f}</div>
            <div class="metric-unit">menit</div></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Total Teoritis (N×E(T))</div>
            <div class="metric-value">{total_teoritis:.2f}</div>
            <div class="metric-unit">menit</div></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Rata-rata per Mahasiswa</div>
            <div class="metric-value">{hasil['rata_rata']:.3f}</div>
            <div class="metric-unit">menit</div></div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Error Relatif</div>
            <div class="metric-value">{error_pct:.2f}</div>
            <div class="metric-unit">%</div></div>""", unsafe_allow_html=True)

    st.markdown('<div class="section-header">📉 Visualisasi Durasi Pelayanan</div>', unsafe_allow_html=True)

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    fig.patch.set_facecolor('#F8FAFC')

    # Bar chart durasi
    ax1 = axes[0]
    ax1.set_facecolor('#F8FAFC')
    colors = plt.cm.Blues(np.linspace(0.4, 0.85, N))
    ax1.bar(range(1, N+1), hasil['durasi'], color=colors, edgecolor='#1E3A8A', linewidth=0.3)
    ax1.axhline(hasil['rata_rata'], color='#DC2626', linestyle='--', lw=1.8,
                label=f'Rata-rata simulasi = {hasil["rata_rata"]:.2f}')
    ax1.axhline(E_T, color='#16A34A', linestyle=':', lw=1.8,
                label=f'E(T) teoritis = {E_T:.1f}')
    ax1.set_xlabel('Mahasiswa ke-', fontsize=10)
    ax1.set_ylabel('Durasi (menit)', fontsize=10)
    ax1.set_title('Durasi Pelayanan Tiap Mahasiswa', fontsize=11, fontweight='bold')
    ax1.legend(fontsize=8.5)
    ax1.grid(axis='y', alpha=0.25)
    ax1.set_xlim(0, N+1)

    # Histogram
    ax2 = axes[1]
    ax2.set_facecolor('#F8FAFC')
    ax2.hist(hasil['durasi'], bins=min(15, N//2+1), color='#3B82F6', edgecolor='#1E3A8A',
             alpha=0.85, density=False)
    ax2.axvline(hasil['rata_rata'], color='#DC2626', linestyle='--', lw=1.8,
                label=f'Rata-rata = {hasil["rata_rata"]:.2f}')
    ax2.axvline(E_T, color='#16A34A', linestyle=':', lw=1.8,
                label=f'E(T) teoritis = {E_T:.1f}')
    ax2.set_xlabel('Durasi (menit)', fontsize=10)
    ax2.set_ylabel('Frekuensi', fontsize=10)
    ax2.set_title('Distribusi Durasi Pelayanan', fontsize=11, fontweight='bold')
    ax2.legend(fontsize=8.5)
    ax2.grid(alpha=0.25)

    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

    st.info(f"ℹ️ **Sistem:** {N} mahasiswa dilayani secara berurutan dengan durasi **Uniform({min_dur}, {max_dur}) menit**.  \n"
            f"Nilai teoritis E(T) = ({min_dur}+{max_dur})/2 = **{E_T} menit**, total teoritis = {N}×{E_T} = **{total_teoritis:.1f} menit**.")


# ════════════════════════════════════════════
# TAB 2: VERIFIKASI
# ════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-header">✅ Verifikasi Model</div>', unsafe_allow_html=True)
    st.markdown("Verifikasi memastikan model telah diimplementasikan sesuai logika dan asumsi yang direncanakan.")

    checks = verifikasi_model(hasil, min_dur, max_dur)
    semua_pass = all(c[1] for c in checks)

    for label, ok in checks:
        icon  = "✅" if ok else "❌"
        status = "PASS" if ok else "FAIL"
        css   = "status-pass" if ok else "status-fail"
        st.markdown(f'{icon} <span class="{css}">[{status}]</span> {label}', unsafe_allow_html=True)

    st.divider()
    if semua_pass:
        st.success("🎉 **Semua verifikasi LULUS.** Model diimplementasikan dengan benar.")
    else:
        st.error("❌ **Ada verifikasi GAGAL.** Periksa kembali implementasi model.")

    st.markdown('<div class="section-header">📐 Detail Logika Model</div>', unsafe_allow_html=True)
    st.markdown("""
    | Komponen | Nilai |
    |---|---|
    | Distribusi durasi | Uniform(min, max) |
    | Waktu mulai M-01 | 0 menit |
    | Waktu mulai M-i | = Waktu selesai M-(i-1) |
    | Waktu selesai M-i | = Waktu mulai M-i + Durasi M-i |
    | Total waktu | = Waktu selesai mahasiswa terakhir |
    """)


# ════════════════════════════════════════════
# TAB 3: VALIDASI
# ════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-header">🔍 Validasi Model</div>', unsafe_allow_html=True)
    st.markdown("Validasi memastikan hasil simulasi merepresentasikan kondisi nyata.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**a. Face Validity**")
        rentang_akal = (N * min_dur, N * max_dur)
        in_range = rentang_akal[0] <= hasil['total_waktu'] <= rentang_akal[1]
        st.write(f"Rentang masuk akal: [{rentang_akal[0]:.0f}, {rentang_akal[1]:.0f}] menit")
        st.write(f"Total simulasi: {hasil['total_waktu']:.2f} menit")
        if in_range:
            st.success("✅ Hasil simulasi masuk akal.")
        else:
            st.error("❌ Hasil di luar rentang yang diharapkan.")

        st.markdown("**b. Perbandingan Teoritis**")
        st.write(f"E(T) = ({min_dur}+{max_dur})/2 = **{E_T} menit**")
        st.write(f"Total teoritis = {N} × {E_T} = **{total_teoritis:.1f} menit**")
        st.write(f"Total simulasi = **{hasil['total_waktu']:.2f} menit**")
        st.write(f"Error relatif = **{error_pct:.2f}%**")
        if error_pct < 10:
            st.success("✅ Error < 10% — Model valid.")
        else:
            st.warning("⚠️ Error ≥ 10% — Perlu kajian ulang.")

    with col2:
        st.markdown("**c. Behavior Validation**")
        h_n_besar  = simulasi_pembagian_ljk(N*2, min_dur, max_dur, seed=int(seed_input))
        h_max_up   = simulasi_pembagian_ljk(N, min_dur, max_dur+1, seed=int(seed_input))
        h_min_down = simulasi_pembagian_ljk(N, max(0.1, min_dur-0.5), max_dur, seed=int(seed_input))

        bv_data = {
            'Perubahan'              : [f'N={N} (baseline)', f'N={N*2} (↑)', f'max_dur={max_dur+1} (↑)', f'min_dur={max(0.1,min_dur-0.5)} (↓)'],
            'Total Waktu (menit)'    : [
                round(hasil['total_waktu'], 2),
                round(h_n_besar['total_waktu'], 2),
                round(h_max_up['total_waktu'], 2),
                round(h_min_down['total_waktu'], 2),
            ],
            'Hasil'                  : [
                '—',
                '✅ Meningkat' if h_n_besar['total_waktu'] > hasil['total_waktu'] else '❌',
                '✅ Meningkat' if h_max_up['total_waktu']  > hasil['total_waktu'] else '❌',
                '✅ Menurun'   if h_min_down['total_waktu'] < hasil['total_waktu'] else '❌',
            ],
        }
        st.dataframe(pd.DataFrame(bv_data), use_container_width=True, hide_index=True)

        st.markdown("**d. Sensitivity Analysis**")
        s1 = simulasi_pembagian_ljk(N, min_dur, max_dur, seed=int(seed_input))['total_waktu']
        s2 = simulasi_pembagian_ljk(N, min_dur+1, max_dur+1, seed=int(seed_input))['total_waktu']
        delta = s2 - s1
        st.write(f"Uniform({min_dur},{max_dur}) → **{s1:.2f} menit**")
        st.write(f"Uniform({min_dur+1},{max_dur+1}) → **{s2:.2f} menit**")
        st.write(f"Δ Total = **{delta:+.2f} menit**")
        if delta > 0:
            st.success("✅ Model sensitif terhadap perubahan parameter utama.")

    # Plot behavior validation
    st.markdown('<div class="section-header">📈 Plot Behavior Validation</div>', unsafe_allow_html=True)
    fig2, ax = plt.subplots(figsize=(10, 4))
    fig2.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#F8FAFC')

    Ns = range(5, N*2+5, 5)
    ts_sim = [simulasi_pembagian_ljk(n, min_dur, max_dur, seed=42)['total_waktu'] for n in Ns]
    ts_teo = [n * E_T for n in Ns]

    ax.plot(Ns, ts_sim, 'o-', color='#2563EB', linewidth=2, markersize=5, label='Simulasi')
    ax.plot(Ns, ts_teo, 's--', color='#DC2626', linewidth=2, markersize=4, label='Teoritis')
    ax.axvline(N, color='gray', linestyle=':', alpha=0.6, label=f'N saat ini ({N})')
    ax.set_xlabel('Jumlah Mahasiswa (N)', fontsize=10)
    ax.set_ylabel('Total Waktu (menit)', fontsize=10)
    ax.set_title('Pengaruh N terhadap Total Waktu', fontsize=11, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(alpha=0.25)
    plt.tight_layout()
    st.pyplot(fig2)
    plt.close()


# ════════════════════════════════════════════
# TAB 4: MULTI-RUN
# ════════════════════════════════════════════
with tab4:
    st.markdown(f'<div class="section-header">📈 Analisis Multi-Run ({num_runs} simulasi)</div>',
                unsafe_allow_html=True)

    with st.spinner(f"Menjalankan {num_runs} simulasi..."):
        multi = [simulasi_pembagian_ljk(N, min_dur, max_dur, seed=i)['total_waktu']
                 for i in range(num_runs)]

    mean_m  = np.mean(multi)
    std_m   = np.std(multi)
    ci_low  = np.percentile(multi, 2.5)
    ci_high = np.percentile(multi, 97.5)

    c1, c2, c3, c4 = st.columns(4)
    metrics = [
        ("Mean Simulasi",      f"{mean_m:.3f}",  "menit"),
        ("Std Deviasi",        f"{std_m:.3f}",   "menit"),
        ("CI Bawah (2.5%)",    f"{ci_low:.3f}",  "menit"),
        ("CI Atas (97.5%)",    f"{ci_high:.3f}", "menit"),
    ]
    for col, (lbl, val, unit) in zip([c1,c2,c3,c4], metrics):
        with col:
            st.markdown(f"""<div class="metric-card">
                <div class="metric-label">{lbl}</div>
                <div class="metric-value">{val}</div>
                <div class="metric-unit">{unit}</div></div>""", unsafe_allow_html=True)

    st.markdown("")
    in_ci = ci_low <= total_teoritis <= ci_high
    err_multi = abs(mean_m - total_teoritis) / total_teoritis * 100

    if in_ci:
        st.success(f"✅ Nilai teoritis ({total_teoritis:.2f} menit) berada **dalam** 95% CI [{ci_low:.2f}, {ci_high:.2f}]. Model valid!")
    else:
        st.warning(f"⚠️ Nilai teoritis ({total_teoritis:.2f} menit) berada **di luar** 95% CI [{ci_low:.2f}, {ci_high:.2f}].")
    st.info(f"Error relatif mean simulasi vs teoritis: **{err_multi:.2f}%**")

    fig3, axes3 = plt.subplots(1, 2, figsize=(13, 4.5))
    fig3.patch.set_facecolor('#F8FAFC')

    ax1 = axes3[0]
    ax1.set_facecolor('#F8FAFC')
    ax1.hist(multi, bins=30, color='#7C3AED', edgecolor='#4C1D95', alpha=0.8)
    ax1.axvline(mean_m, color='#DC2626', linestyle='--', lw=1.8, label=f'Mean = {mean_m:.2f}')
    ax1.axvline(total_teoritis, color='#16A34A', linestyle=':', lw=2, label=f'Teoritis = {total_teoritis:.1f}')
    ax1.axvspan(ci_low, ci_high, alpha=0.12, color='blue', label='95% CI')
    ax1.set_xlabel('Total Waktu (menit)', fontsize=10)
    ax1.set_ylabel('Frekuensi', fontsize=10)
    ax1.set_title(f'Distribusi Total Waktu ({num_runs} Run)', fontsize=11, fontweight='bold')
    ax1.legend(fontsize=8.5)
    ax1.grid(alpha=0.25)

    ax2 = axes3[1]
    ax2.set_facecolor('#F8FAFC')
    cum_mean = np.cumsum(multi) / np.arange(1, num_runs+1)
    ax2.plot(range(1, num_runs+1), cum_mean, color='#2563EB', linewidth=1.5, label='Cumulative Mean')
    ax2.axhline(total_teoritis, color='#DC2626', linestyle='--', lw=1.8, label=f'Teoritis = {total_teoritis:.1f}')
    ax2.set_xlabel('Jumlah Run', fontsize=10)
    ax2.set_ylabel('Cumulative Mean (menit)', fontsize=10)
    ax2.set_title('Konvergensi Cumulative Mean', fontsize=11, fontweight='bold')
    ax2.legend(fontsize=8.5)
    ax2.grid(alpha=0.25)

    plt.tight_layout()
    st.pyplot(fig3)
    plt.close()


# ════════════════════════════════════════════
# TAB 5: DATA DETAIL
# ════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-header">📋 Tabel Detail Simulasi</div>', unsafe_allow_html=True)

    df_show = hasil['detail'].copy()
    st.dataframe(df_show, use_container_width=True, hide_index=True, height=450)

    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        csv = df_show.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="⬇️ Download CSV",
            data=csv,
            file_name=f"simulasi_ljk_N{N}.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col_dl2:
        st.info(f"Total {len(df_show)} baris data | N={N} mahasiswa")

    st.divider()
    st.markdown("### 📌 Ringkasan Statistik Durasi")
    st.dataframe(df_show['Durasi (menit)'].describe().rename('Statistik').to_frame(),
                 use_container_width=False)


# ─── Footer ───────────────────────────────────────────────────────────────────
st.divider()
st.markdown(
    "<div style='text-align:center; color:#94A3B8; font-size:0.82rem;'>"
    "Praktikum 6 — Pemodelan & Simulasi · Simulasi Pembagian Lembar Jawaban Ujian"
    "</div>",
    unsafe_allow_html=True
)
