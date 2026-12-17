import streamlit as st

from database import add_supplier, delete_supplier, get_suppliers, update_supplier
from ui.components import header, show_table


def supplier_page():
    header("Data Supplier", "Kelola alternatif supplier ayam yang akan dinilai.")
    data = get_suppliers()
    if data:
        show_table(data, ["kode_supplier", "nama_supplier", "alamat", "no_telepon", "keterangan"],
                   column_config={"kode_supplier": "Kode", "nama_supplier": "Nama Supplier",
                                  "no_telepon": "Nomor Telepon", "keterangan": "Keterangan"})
    else:
        st.info("Belum ada supplier.")
    add_col, edit_col = st.columns(2)
    with add_col, st.expander("＋ Tambah supplier"):
        with st.form("add_supplier"):
            code = st.text_input("Kode supplier", placeholder="A6")
            name = st.text_input("Nama supplier")
            address = st.text_input("Alamat")
            phone = st.text_input("Nomor telepon")
            note = st.text_area("Keterangan")
            if st.form_submit_button("Simpan supplier", type="primary", use_container_width=True):
                try:
                    add_supplier(code, name, address, phone, note)
                    st.success("Supplier berhasil ditambahkan.")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
    with edit_col, st.expander("✎ Ubah / hapus supplier"):
        if data:
            options = {f"{x['kode_supplier']} — {x['nama_supplier']}": x for x in data}
            item = options[st.selectbox("Pilih supplier", list(options))]
            with st.form("edit_supplier"):
                name = st.text_input("Nama supplier", item["nama_supplier"])
                address = st.text_input("Alamat", item.get("alamat") or "")
                phone = st.text_input("Nomor telepon", item.get("no_telepon") or "")
                note = st.text_area("Keterangan", item.get("keterangan") or "")
                save, delete = st.columns(2)
                do_save = save.form_submit_button("Simpan perubahan")
                do_delete = delete.form_submit_button("Hapus")
                if do_save:
                    update_supplier(item["id"], name, address, phone, note)
                    st.success("Data diperbarui.")
                    st.rerun()
                if do_delete:
                    try:
                        delete_supplier(item["id"])
                        st.success("Supplier dihapus.")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))
