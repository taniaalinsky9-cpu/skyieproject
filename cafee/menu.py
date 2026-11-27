import streamlit as st
import mysql.connector
import pandas as pd

st.set_page_config(layout="wide")

CSS = """
<style>
.stat-card{
    position:relative; overflow:hidden;
    display:flex; align-items:center; gap:12px;
    box-sizing:border-box; width:100%;
    padding:24px 16px; min-height:120px;
    border-radius:20px;
    box-shadow:0 2px 10px rgba(0,0,0,.08);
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
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div{
    background:#203963 !important;
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p{
    color:#ffffff !important;
}
.stApp{
    background:#eef5ff !important;
}
header[data-testid="stHeader"]{
    background:transparent !important;
}
</style>
"""

def stat_card(icon, value, label, bg, circle):
    return (
        f'<div class="stat-card" style="background:{bg}">'
        f'<div class="icon-circle" style="background:{circle}">{icon}</div>'
        f'<div><div class="stat-num">{value}</div>'
        f'<div class="stat-label">{label}</div></div>'
        f'<div class="bg-icon">{icon}</div>'
        f'</div>'
    )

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

def ambil_statistik():
    db = mysql.connector.connect(
        host="localhost", port=3306, user="root",
        password="", database="villa_sky"
    )
    cur = db.cursor()
    cur.execute("""
        SELECT COUNT(*),
               COALESCE(SUM(`Status` <> 'Available'), 0),
               COALESCE(SUM(`Jumlah Tamu`), 0)
        FROM menu
    """)
    total_villa, booking, tamu = cur.fetchone()
    cur.close()
    db.close()
    return int(total_villa), int(booking), int(tamu)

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

        total_villa, booking, tamu = ambil_statistik()

        stats = [
            ("🏠", str(total_villa), "Total Villa", "linear-gradient(135deg,#ffd6e5,#ffeef4)", "#f9b8d0"),
            ("📅", str(booking), "Bookings", "linear-gradient(135deg,#e6f7ee,#f6fcf9)", "#bbf7d0"),
            ("👥", str(tamu), "Total Tamu", "linear-gradient(135deg,#fff1e0,#fffaf3)", "#fed7aa"),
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

        #menambahkan tambah villa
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

        #menambahkan edit villa
        with st.expander("Edit Villa", expanded=False):
            if df.empty:
                st.info("Belum ada data villa.")
            else:
                kode_edit = st.selectbox(
                    "Pilih villa",
                    df["Kode Villa"].tolist(),
                    format_func=lambda k: f"{k} - " + df.loc[df["Kode Villa"] == k, "Nama Villa"].iloc[0],
                    key="pilih_edit"
                )
                row = df[df["Kode Villa"] == kode_edit].iloc[0]
                st.caption(f"Villa: {row['Nama Villa']}  |  Harga: {row['Harga']}")

                def ke_tanggal(v):
                    return None if pd.isna(v) else pd.to_datetime(v).date()

                opsi_status = ["Available", "Unavailable"]
                idx_status = opsi_status.index(row["Status"]) if row["Status"] in opsi_status else 0

                with st.form(f"form_edit_{kode_edit}"):
                    c1, c2 = st.columns(2)
                    penyewa_e = c1.text_input("Nama Penyewa", value=row["Nama Penyewa"] or "", key=f"penyewa_e_{kode_edit}")
                    tamu_e = c2.number_input("Jumlah Tamu", min_value=0, step=1, value=int(row["Jumlah Tamu"]), key=f"tamu_e_{kode_edit}")
                    masuk_e = c1.date_input("Tanggal Masuk", value=ke_tanggal(row["Tanggal Masuk"]), key=f"masuk_e_{kode_edit}")
                    keluar_e = c2.date_input("Tanggal Keluar", value=ke_tanggal(row["Tanggal Keluar"]), key=f"keluar_e_{kode_edit}")
                    status_e = c1.selectbox("Status", opsi_status, index=idx_status, key=f"status_e_{kode_edit}")

                    simpan_edit = st.form_submit_button("Simpan Perubahan")

                if simpan_edit:
                    db3 = mysql.connector.connect(
                        host="localhost", port=3306, user="root",
                        password="", database="villa_sky"
                    )
                    cur = db3.cursor()
                    cur.execute(
                        """UPDATE menu SET
                           `Nama Penyewa`=%s, `Jumlah Tamu`=%s,
                           `Tanggal Masuk`=%s, `Tanggal Keluar`=%s, `Status`=%s
                           WHERE `Kode Villa`=%s""",
                        (penyewa_e, int(tamu_e), masuk_e, keluar_e,
                         status_e, int(kode_edit))
                    )
                    db3.commit()
                    db3.close()
                    st.success("Data villa berhasil diubah!")
                    st.rerun()
        


    elif pilihan == "Logout":
        st.session_state["login"] = False
        st.session_state["username"] = ""
        st.rerun()

    