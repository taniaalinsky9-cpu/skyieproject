import streamlit as st
import mysql.connector
import menu
from pathlib import Path

st.set_page_config(layout="wide")

st.markdown("""
<style>
.stApp{
    background:#eef5ff !important;
}
header[data-testid="stHeader"]{
    background:transparent !important;
}
</style>
""", unsafe_allow_html=True)

# Mengecek status login
if "login" not in st.session_state:
    st.session_state["login"] = False

# =====================
# HALAMAN LOGIN
# =====================
if not st.session_state["login"]:

    st.image(str(Path(__file__).parent / "foto" / "foto1.png"))

    pilihan = st.radio(
        "Pilih Aktivitas",
        ["Login", "Register"],
        horizontal=True
    )

    # LOGIN
    if pilihan == "Login":

        st.subheader("Login Pengguna")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Masuk"):

            db = mysql.connector.connect(
                host="localhost",
                port=3306,
                user="root",
                password="",
                database="villa_sky"
            )

            cursor = db.cursor()

            sql = "SELECT * FROM users WHERE username=%s AND password=%s"
            cursor.execute(sql, (username, password))

            hasil = cursor.fetchone()

            if hasil:
                st.session_state["login"] = True
                st.session_state["username"] = username
                st.rerun()
            else:
                st.error("Login Gagal!")

            cursor.close()
            db.close()

    # REGISTER
    elif pilihan == "Register":

        st.subheader("Pendaftaran Pengguna Baru")

        nama = st.text_input("Nama")
        username = st.text_input("Username Baru")
        no_telepon = st.text_input("Nomor Telepon")
        password = st.text_input("Password Baru", type="password")

        if st.button("Daftar"):

            nama = nama.strip()
            username = username.strip()
            no_telepon = no_telepon.strip()

            # Validasi tidak boleh kosong
            if nama == "" or username == "" or no_telepon == "" or password == "":
                st.error("Semua kolom wajib diisi!")

            elif not no_telepon.isdigit():
                st.error("Nomor telepon hanya boleh berisi angka!")

            else:
                db = mysql.connector.connect(
                    host="localhost",
                    port=3306,
                    user="root",
                    password="",
                    database="villa_sky"
                )
                cursor = db.cursor()

                # Cek username sudah dipakai atau belum
                cursor.execute(
                    "SELECT * FROM users WHERE username=%s", (username,)
                )

                if cursor.fetchone():
                    st.error("Username sudah digunakan, pilih yang lain!")
                else:
                    sql = """
                    INSERT INTO users (nama, username, no_telepon, password)
                    VALUES (%s, %s, %s, %s)
                    """
                    cursor.execute(sql, (nama, username, no_telepon, password))
                    db.commit()
                    st.success("Register Berhasil!")

                cursor.close()
                db.close()

# =====================
# HALAMAN MENU
# =====================
else:
    menu.tampilkan_menu()
