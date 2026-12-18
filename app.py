from __future__ import annotations

import statistics
import timeit
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from algorithms import fibonacci_iterative, fibonacci_recursive

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "populasi_indonesia_bps.csv"
BPS_TABLE_URL = "https://www.bps.go.id/id/statistics-table/2/MTk3NSMy/jumlah-penduduk-pertengahan-tahun.html"
BPS_SP2020_URL = "https://www.bps.go.id/id/pressrelease/2021/01/21/1854/hasil-sensus-penduduk-2020.html"

st.set_page_config(page_title="Fibonacci & Populasi Indonesia", page_icon="📈", layout="wide")


@st.cache_data
def load_population() -> pd.DataFrame:
    data = pd.read_csv(DATA_FILE)
    data["tahun"] = data["tahun"].astype(int)
    data["populasi_juta_jiwa"] = data["populasi_juta_jiwa"].astype(float)
    return data


def measure_seconds(function, n: int, repeats: int = 3) -> float:
    """Median waktu per pemanggilan; batch adaptif untuk mengurangi noise timer."""
    call = lambda: function(n)
    pilot = timeit.timeit(call, number=1)
    # For slow recursive inputs, reuse the pilot measurement to keep the UI responsive.
    if pilot >= 0.05:
        return pilot
    calls = max(1, min(50_000, int(0.02 / max(pilot, 1e-12))))
    samples = timeit.repeat(call, repeat=repeats, number=calls)
    return statistics.median(samples) / calls


def run_benchmark(sizes: list[int]) -> pd.DataFrame:
    rows = []
    for n in sorted(set(sizes)):
        for name, function in (
            ("Iteratif", fibonacci_iterative),
            ("Rekursif naif", fibonacci_recursive),
        ):
            elapsed = measure_seconds(function, n)
            rows.append({
                "Ukuran input (n)": n,
                "Algoritma": name,
                "Running time (ms)": elapsed * 1000,
                "F(n)": fibonacci_iterative(n),
            })
    return pd.DataFrame(rows)


def benchmark_figure(results: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for name in ("Iteratif", "Rekursif naif"):
        part = results[results["Algoritma"] == name]
        fig.add_trace(go.Scatter(
            x=part["Ukuran input (n)"],
            y=part["Running time (ms)"],
            mode="lines+markers",
            name=name,
        ))
    fig.update_layout(
        title="Perbandingan running time Fibonacci",
        xaxis_title="Ukuran input (n)",
        yaxis_title="Running time (ms, skala logaritmik)",
        yaxis_type="log",
        height=430,
        margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


def population_figure(data: pd.DataFrame) -> go.Figure:
    frame = data.copy()
    base_population = frame["populasi_juta_jiwa"].iloc[0]
    frame["Indeks populasi BPS"] = frame["populasi_juta_jiwa"] / base_population * 100
    frame["Fibonacci"] = [fibonacci_iterative(i + 1) for i in range(len(frame))]
    frame["Indeks Fibonacci"] = frame["Fibonacci"] / frame["Fibonacci"].iloc[0] * 100

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=frame["tahun"], y=frame["Indeks populasi BPS"],
        mode="lines+markers", name="Indeks populasi BPS",
    ))
    fig.add_trace(go.Scatter(
        x=frame["tahun"], y=frame["Indeks Fibonacci"],
        mode="lines+markers", name="Indeks Fibonacci ilustratif",
    ))
    fig.update_layout(
        title="Indeks pertumbuhan (tahun awal = 100)",
        xaxis_title="Tahun",
        yaxis_title="Indeks",
        height=430,
        margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


population = load_population()

st.title("📈 Fibonacci & Pertumbuhan Populasi Indonesia")
st.caption("Tugas Besar Analisis Kompleksitas Algoritma · Python + Streamlit")
st.write(
    "Aplikasi ini membandingkan efisiensi Fibonacci iteratif dan rekursif naif, "
    "serta menampilkan data historis populasi Indonesia dari BPS sebagai konteks "
    "untuk membahas pertumbuhan non-linear."
)

with st.sidebar:
    st.header("Sumber data")
    st.link_button("Tabel jumlah penduduk BPS", BPS_TABLE_URL, use_container_width=True)
    st.link_button("Hasil SP2020", BPS_SP2020_URL, use_container_width=True)
    st.divider()
    st.caption("Benchmark rekursif dibatasi sampai n = 35 untuk mencegah waktu eksekusi terlalu lama.")

tab_intro, tab_benchmark, tab_population, tab_analysis = st.tabs([
    "Ringkasan", "Benchmark Algoritma", "Populasi vs Fibonacci", "Analisis Kompleksitas"
])

with tab_intro:
    st.subheader("Gambaran proyek")
    c1, c2, c3 = st.columns(3)
    c1.metric("Data populasi", f"{len(population)} tahun")
    c2.metric("Rentang data", f"{population['tahun'].min()}–{population['tahun'].max()}")
    c3.metric("Batas input benchmark", "n = 35")

    left, right = st.columns(2)
    with left:
        st.markdown("**Fibonacci iteratif**")
        st.code("a, b = 0, 1\nfor _ in range(n):\n    a, b = b, a + b\nreturn a", language="python")
        st.success("Waktu O(n) · ruang tambahan O(1)")
    with right:
        st.markdown("**Fibonacci rekursif naif**")
        st.code("if n < 2:\n    return n\nreturn fib(n - 1) + fib(n - 2)", language="python")
        st.warning("Waktu eksponensial · ruang call stack O(n)")

    st.info(
        "Fibonacci dipakai sebagai ilustrasi pertumbuhan non-linear, bukan sebagai model "
        "demografi atau metode prediksi jumlah penduduk Indonesia."
    )

with tab_benchmark:
    st.subheader("Uji running time algoritma")
    st.write("Kedua algoritma menghitung F(n) yang sama. Perbandingan dilakukan pada waktu eksekusinya.")

    with st.form("benchmark_form"):
        input_n = st.slider("Input utama (n)", min_value=1, max_value=35, value=25)
        sizes = st.multiselect(
            "Ukuran input untuk grafik",
            options=list(range(5, 36)),
            default=[5, 10, 15, 20, 25, 30, 32, 34, 35],
        )
        run = st.form_submit_button("Jalankan benchmark", type="primary", use_container_width=True)

    if run:
        all_sizes = sorted(set(sizes + [input_n]))
        with st.spinner("Mengukur running time kedua algoritma..."):
            st.session_state["benchmark_results"] = run_benchmark(all_sizes)
            st.session_state["benchmark_input_n"] = input_n

    results = st.session_state.get("benchmark_results")
    if results is None:
        st.info("Atur ukuran input, lalu klik Jalankan benchmark.")
    else:
        main_n = st.session_state["benchmark_input_n"]
        main = results[results["Ukuran input (n)"] == main_n].set_index("Algoritma")
        iterative_ms = float(main.loc["Iteratif", "Running time (ms)"])
        recursive_ms = float(main.loc["Rekursif naif", "Running time (ms)"])
        iterative_value = int(main.loc["Iteratif", "F(n)"])
        recursive_value = int(main.loc["Rekursif naif", "F(n)"])

        st.markdown(f"#### Hasil untuk n = {main_n}")
        if iterative_value == recursive_value:
            st.success(f"Kedua algoritma menghasilkan F({main_n}) = {iterative_value:,}.")
        else:
            st.error("Hasil kedua algoritma tidak sama. Periksa implementasi.")

        m1, m2, m3 = st.columns(3)
        m1.metric("Iteratif", f"{iterative_ms:.6f} ms")
        m2.metric("Rekursif naif", f"{recursive_ms:.6f} ms")
        m3.metric(
            "Rasio rekursif / iteratif",
            f"{recursive_ms / iterative_ms:,.2f}×" if iterative_ms > 0 else "Tidak tersedia",
        )

        st.plotly_chart(benchmark_figure(results), use_container_width=True)
        st.dataframe(
            results.style.format({"Running time (ms)": "{:.6f}"}),
            hide_index=True,
            use_container_width=True,
        )
        st.download_button(
            "Unduh hasil benchmark CSV",
            data=results.to_csv(index=False).encode("utf-8"),
            file_name="hasil_benchmark_fibonacci.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.caption(
            "Pemanggilan cepat diukur dengan median tiga pengulangan dan batch adaptif. Untuk "
            "rekursif yang lambat (>= 0,05 detik), satu pemanggilan dipakai agar benchmark tetap "
            "responsif. Hasil dapat berbeda menurut perangkat dan beban sistem."
        )

with tab_population:
    st.subheader("Tren populasi historis dan ilustrasi Fibonacci")
    st.write(
        "Data populasi ditampilkan dalam juta jiwa. Kedua seri dinormalisasi menjadi indeks "
        "dengan tahun awal = 100 agar pola pertumbuhan dapat dibandingkan."
    )
    st.plotly_chart(population_figure(population), use_container_width=True)

    table = population.copy()
    base = table["populasi_juta_jiwa"].iloc[0]
    table["Indeks populasi (awal = 100)"] = table["populasi_juta_jiwa"] / base * 100
    table["Pertumbuhan tahunan (%)"] = table["populasi_juta_jiwa"].pct_change() * 100
    table["Fibonacci ilustratif"] = [fibonacci_iterative(i + 1) for i in range(len(table))]
    table["Indeks Fibonacci (awal = 100)"] = (
        table["Fibonacci ilustratif"] / table["Fibonacci ilustratif"].iloc[0] * 100
    )
    st.dataframe(
        table.rename(columns={
            "tahun": "Tahun",
            "populasi_juta_jiwa": "Populasi (juta jiwa)",
            "jenis_data": "Keterangan sumber data",
        }).round(3),
        hide_index=True,
        use_container_width=True,
    )
    st.download_button(
        "Unduh dataset populasi CSV",
        data=population.to_csv(index=False).encode("utf-8"),
        file_name="populasi_indonesia_bps.csv",
        mime="text/csv",
        use_container_width=True,
    )
    st.warning(
        "Fibonacci bukan model demografi resmi dan tidak digunakan untuk memproyeksikan penduduk. "
        "Data 2020 berasal dari SP2020 (September), sedangkan 2021–2024 merupakan proyeksi BPS."
    )
    st.markdown(f"- Sumber: [BPS — Jumlah Penduduk Pertengahan Tahun]({BPS_TABLE_URL})")
    st.markdown(f"- Sumber: [BPS — Hasil Sensus Penduduk 2020]({BPS_SP2020_URL})")

with tab_analysis:
    st.subheader("Analisis kompleksitas")
    st.markdown(
        "| Aspek | Iteratif | Rekursif naif |\n"
        "|---|---:|---:|\n"
        "| Cara kerja | Perulangan n kali | Memanggil F(n−1) dan F(n−2) |\n"
        "| Kompleksitas waktu | O(n) | O(2ⁿ) sebagai batas atas sederhana |\n"
        "| Ruang tambahan | O(1) | O(n) untuk call stack |"
    )
    st.markdown("**Mengapa rekursif lebih lambat?**")
    st.write(
        "Rekursif naif menghitung banyak submasalah berulang kali. Contohnya, F(n−2) "
        "dihitung kembali melalui cabang lain. Pada iteratif, dua variabel menyimpan dua "
        "nilai sebelumnya sehingga setiap langkah hanya melakukan satu penjumlahan."
    )
    st.markdown("**Catatan metodologi**")
    st.write(
        "Analisis kompleksitas di atas menggunakan model dasar yang menganggap operasi "
        "aritmetika bilangan bulat sebagai operasi konstan. Integer Python memiliki presisi "
        "arbitrer, sehingga biaya operasi aritmetika riil dapat bertambah saat bilangan membesar."
    )
    st.write(
        "Running time empiris dipengaruhi perangkat, versi Python, beban sistem, dan noise "
        "pengukuran. Kesimpulan perlu menggabungkan analisis teoretis dengan hasil benchmark."
    )

st.divider()
st.caption("Tugas Besar AKA · Dataset populasi: BPS · Implementasi: Python + Streamlit")
