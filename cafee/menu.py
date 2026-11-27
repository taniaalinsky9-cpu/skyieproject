import streamlit as st
import mysql.connector
import pandas as pd

st.set_page_config(layout="wide")

CSS = """
<style>
.stat-card{
    .stat-card{
    position:relative; overflow:hidden;
    display:flex; align-items:center; gap:12px;
    box-sizing:border-box; width:100%;
    padding:24px 16px; min-height:120px;
    border-radius:70px;
    box-shadow:0 2px 8px rgba(0,0,0,.06);
}
.icon-circle{
    width:56px; height:56px; border-radius:50%;
    display:flex; align-items:center; justify-content:center;
    font-size:26px; flex-shrink:0;
}
.stat-num{font-size:24px; font-weight:700; color:#111; line-height:1.15;}
.stat-label{font-size:13px; color:#666; margin-top:2px;}
.bg-icon{
    position:absolute; right:-6px; bottom:-10px;
    font-size:90px; opacity:.08;
}
</style>
"""

def stat_card(icon, value, label, bg, circle):
    return f"""
    <div class="stat-card" style="background:{bg}">
        <div class="icon-circle" style="background:{circle}">{icon}</div>
        <div>
            <div class="stat-num">{value}</div>
            <div class="stat-label">{label}</div>
        </div>
        <div class="bg-icon">{icon}</div>
    </div>"""

def tampilkan_menu():
    st.sidebar.title("Sky Villa")
    pilihan = st.sidebar.selectbox(
        "Pilih Menu",
        ["Home", "Manage Villas", "Logout"]
    )

    st.markdown(CSS, unsafe_allow_html=True)

    if pilihan == "Home":
        st.image("foto/foto1.png")
        st.success("Welcome Sky Villa Book, " + st.session_state["username"])

        stats = [
            ("🏠", "5", "Total Villa", "linear-gradient(135deg,#eaf2ff,#f8fbff)", "#bfdbfe"),
            ("📅", "2", "Bookings", "linear-gradient(135deg,#e6f7ee,#f6fcf9)", "#bbf7d0"),
            ("👥", "7", "Total Tamu", "linear-gradient(135deg,#fff1e0,#fffaf3)", "#fed7aa"),
        ]
        cols = st.columns(4)
        for col, s in zip(cols, stats):
            col.markdown(stat_card(*s), unsafe_allow_html=True)

    elif pilihan == "Manage Villas":
        st.image("foto/foto1.png")
        st.title("Daftar Villa")

        db = mysql.connector.connect(
            host="localhost",
            port=3306,
            user="root",
            password="",
            database="villa_sky"
        )
        df = pd.read_sql("SELECT * FROM menu", db)
        st.dataframe (df)
        st.write("Jumlah Villa:", len(df))
        db.close()
        with st.expander(" Tambah Villa Baru", expanded=False):
                    with st.form("form_tambah_villa", clear_on_submit=True):
                        c1, c2 = st.columns(2)
                        kode = c1.number_input("Kode Villa",min_value=0, step=1)
                        nama = c2.text_input("Nama Villa")
                        harga = c1.number_input("Harga", min_value=0, step=1000)
                        penyewa = c2.text_input("Nama Penyewa (boleh kosong)")
                        masuk = c2.date_input("Tanggal Masuk", value=None)
                        keluar = c1.date_input("Tanggal Keluar", value=None)
                        tamu = c1.number_input("Jumlah Tamu", min_value=0, step=1)
                        status = c2.selectbox("Status", ["Available", "Unavailable"])

                        simpan = st.form_submit_button("Simpan")

                    if simpan:
                        if not nama:
                            st.error("Nama villa wajib diisi.")
                        else:
                            harga_txt = f"{int(harga):,}".replace(",", ".")
                            db2 = mysql.connector.connect(
                                host="localhost", port=3306, user="root",
                                password="", database="villa_sky"
                            )
                            cur = db2.cursor()
                            cur.execute(
                                """INSERT INTO menu
                                (`Nama Villa`, `Nama Penyewa`, `Jumlah Tamu`,
                                `Tanggal Masuk`, `Tanggal Keluar`, `Harga`, `Status`)
                                VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                                (nama, penyewa, tamu, masuk, keluar, harga_txt, status)
                            )
                            db2.commit()
                            db2.close()
                            st.success("Villa berhasil ditambahkan!")
                            st.rerun()

    elif pilihan == "Logout":
        st.session_state["login"] = False
        st.session_state["username"] = ""
        st.rerun()

    