import sqlite3
import tkinter as tk
import tkinter.messagebox as msg
from tkinter import ttk

def koneksi():
    con = sqlite3.connect("Input_nilai_Siswa.db")
    return con

def create_table():
    con = koneksi()
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL,
            Biologi INTEGER,
            Fisika INTEGER,
            Inggris INTEGER,
            PrediksiFakultas TEXT
        )
    """)
    con.commit()
    con.close()

def insertsiswa(Name, Biologi, Fisika, Inggris, PrediksiFakultas):
    con = koneksi()
    cur = con.cursor()
    cur.execute(
        "INSERT INTO students (Name, Biologi, Fisika, Inggris, PrediksiFakultas) VALUES (?, ?, ?, ?, ?)",
        (Name, Biologi, Fisika, Inggris, PrediksiFakultas)
    )
    con.commit()
    rowid = cur.lastrowid
    con.close()
    return rowid

def readsiswa():
    con = koneksi()
    cur = con.cursor()
    cur.execute("SELECT ID, Name, Biologi, Fisika, Inggris, PrediksiFakultas FROM students ORDER BY ID")
    rows = cur.fetchall()
    con.close()
    return rows

def Prediksi_Fakultas(biologi, fisika, inggris):
    if biologi >= fisika and biologi >= inggris:
        return "Fakultas  Kedokteran"
    elif fisika >= biologi and fisika >= inggris:
        return "Fakultas Sains / Teknik"
    else:
        return "Fakultas Bahasa"

create_table()

class Prediksisiswa(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Prediksi Fakultas")
        self.configure(bg="#f0f2f5")
        self.geometry("950x500")

        frm = tk.Frame(self, bg="#ffffff", padx=12, pady=12)
        frm.pack(padx=16, pady=12, fill="x")

        tk.Label(frm, text="Nama:", bg="#ffffff").grid(row=0, column=0, sticky="w")
        self.ent_name = tk.Entry(frm, width=10)
        self.ent_name.grid(row=0, column=1, sticky="w", padx=6, pady=6)

        tk.Label(frm, text="Biologi:", bg="#ffffff").grid(row=1, column=0, sticky="w")
        self.ent_biologi = tk.Entry(frm, width=10)
        self.ent_biologi.grid(row=1, column=1, sticky="w", padx=6, pady=6)

        tk.Label(frm, text="Fisika:", bg="#ffffff").grid(row=1, column=2, sticky="w")
        self.ent_fisika = tk.Entry(frm, width=10)
        self.ent_fisika.grid(row=1, column=3, sticky="w", padx=6, pady=6)

        tk.Label(frm, text="Inggris:", bg="#ffffff").grid(row=1, column=4, sticky="w")
        self.ent_inggris = tk.Entry(frm, width=10)
        self.ent_inggris.grid(row=1, column=5, sticky="w", padx=6, pady=6)

        btn_frame = tk.Frame(frm, bg="#ffffff")
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        self.btn_add = tk.Button(btn_frame, text="Submit", command=self.insertdata)
        self.btn_add.pack(side="left", padx=6)
        self.btn_refresh = tk.Button(btn_frame, text="Refresh", command=self.read_data)
        self.btn_refresh.pack(side="left", padx=6)

        cols = ("ID", "Nama", "Biologi", "Fisika", "Inggris", "Prediksi Fakultas")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=15)
        for col in cols:
            self.tree.heading(col, text=col)
            if col == "ID":
                self.tree.column(col, width=50, anchor="center")
            else:
                self.tree.column(col, width=150, anchor="center")
        self.tree.pack(padx=16, pady=(0,12), fill="both", expand=True)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        self.read_data()

    def validate_inputs(self):
        nama = self.ent_name.get().strip()
        try:
            bio = int(self.ent_biologi.get())
            fis = int(self.ent_fisika.get())
            ing = int(self.ent_inggris.get())
            #validasi 0-100
            if not (0 <= bio <= 100 and 0 <= fis <= 100 and 0 <= ing <= 100):
                msg.showerror("Error", "Nilai harus antara 0 sampai 100")
                return None
        except ValueError:
            msg.showerror("Error", "Nilai harus berupa angka >= 0")
            return None
        if not nama:
            msg.showwarning("Peringatan", "Nama tidak boleh kosong")
            return None
        return nama, bio, fis, ing

    def insertdata(self):
        val = self.validate_inputs()
        if not val:
            return
        nama, bio, fis, ing = val
        fakultas = Prediksi_Fakultas(bio, fis, ing)
        try:
            new_id = insertsiswa(nama, bio, fis, ing, fakultas)
            msg.showinfo("Sukses", f"Data disimpan! Prediksi: {fakultas}")
            self.read_data()
            self.clear_inputs()
        except Exception as e:
            msg.showerror("DB Error", str(e))

    def read_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            rows = readsiswa()
            for r in rows:
                self.tree.insert("", tk.END, values=r)
        except Exception as e:
            msg.showerror("DB Error", str(e))

    def clear_inputs(self):
        self.ent_name.delete(0, tk.END)
        self.ent_biologi.delete(0, tk.END)
        self.ent_fisika.delete(0, tk.END)
        self.ent_inggris.delete(0, tk.END)

    def on_tree_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        item = self.tree.item(sel[0])
        _, nama, bio, fis, ing, _ = item["values"]

        self.ent_name.delete(0, tk.END)
        self.ent_name.insert(0, nama)

        self.ent_biologi.delete(0, tk.END)
        self.ent_biologi.insert(0, str(bio))

        self.ent_fisika.delete(0, tk.END)
        self.ent_fisika.insert(0, str(fis))

        self.ent_inggris.delete(0, tk.END)
        self.ent_inggris.insert(0, str(ing))

if __name__ == "__main__":
    app = Prediksisiswa()
    app.mainloop()
