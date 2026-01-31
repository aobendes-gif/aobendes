import sys
import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import json, os, datetime, textwrap

import sys
import os

# --- EXE İÇİN KAYNAK YOLU (Logolar için) ---
def kaynak_yolu(goreceli_yol):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, goreceli_yol)

# --- VERİTABANI YOLLARI (Sabitlendi) ---
# Programın çalıştığı klasörü net bir şekilde alır
CALISMA_DIZINI = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(_file_))

# Veritabanı ve ayarlar artık EXE'nin tam yanındaki klasörde aranacak
DB_YOLU = os.path.join(CALISMA_DIZINI, "veritabani_pro.json")
AYAR_YOLU = os.path.join(CALISMA_DIZINI, "ayarlar.json")

# Logolar EXE'nin içine gömüldüğü için burası aynı kalıyor
LOGO_ICO = kaynak_yolu("kocluk_logo.ico")
LOGO_PNG = kaynak_yolu("logo.png")

musteriler = []
kocluk_kutulari = {}

# --- YARDIMCI FONKSİYONLAR ---
def ayar_yukle():
    if os.path.exists(AYAR_YOLU):
        try:
            with open(AYAR_YOLU, "r") as f: return json.load(f)
        except: pass
    return {"sifre": "1234"}

def ayar_kaydet(ayarlar):
    with open(AYAR_YOLU, "w") as f: json.dump(ayarlar, f)

def verileri_yukle():
    global musteriler
    if os.path.exists(DB_YOLU):
        try:
            with open(DB_YOLU, "r", encoding="utf-8") as f: musteriler = json.load(f)
        except: musteriler = []

def verileri_kaydet():
    with open(DB_YOLU, "w", encoding="utf-8") as f:
        json.dump(musteriler, f, ensure_ascii=False, indent=4)

def ekran_ortala(pencere, g, y):
    pencere.update_idletasks()
    sw = pencere.winfo_screenwidth()
    sh = pencere.winfo_screenheight()
    x = (sw // 2) - (g // 2)
    y_pos = (sh // 2) - (y // 2)
    pencere.geometry(f'{g}x{y}+{x}+{y_pos-40}')

# --- PDF OLUŞTURMA (GÜNCELLENDİ) ---
def pdf_olustur():
    try:
        from reportlab.pdfgen import canvas
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        
        # PDF'i EXE'nin tam yanındaki klasöre kaydeder
        yol = os.path.join(CALISMA_DIZINI, f"AOB_Rapor_{datetime.date.today().strftime('%d%m%Y')}.pdf")
        
        # Yazı tipi yolunu Windows standartlarına göre garantiye alalım
        font_yolu = "C:/Windows/Fonts/arial.ttf"
        if not os.path.exists(font_yolu):
             # Eğer arial.ttf yoksa standart bir fonta döner (Hata vermemesi için)
             pdfmetrics.registerFont(TTFont('Arial-TR', 'Helvetica'))
        else:
             pdfmetrics.registerFont(TTFont('Arial-TR', font_yolu))

        c = canvas.Canvas(yol)
        y = 800
        for m in musteriler:
            c.setFont("Arial-TR", 16)
            c.drawString(50, y, f"DANIŞAN: {m.get('Ad', '').upper()}")
            y -= 25
            c.setFont("Arial-TR", 10)
            c.drawString(50, y, f"TC: {m.get('TC', '-')} | Tel: {m.get('Tel', '-')} | Kayıt: {m.get('Kayit', '-')}")
            y -= 30
            
            notlar = [("GİZLİLİK", "GIZ"), ("ANLAŞMA", "ANL"), ("İÇERİK", "ICE"), 
                      ("FARKINDALIK", "FAR"), ("SONUÇ", "SON"), ("GÜVEN", "GUV")]
            
            for baslik, anahtar in notlar:
                c.setFont("Arial-TR", 11)
                c.drawString(60, y, f"• {baslik}:")
                y -= 15
                c.setFont("Arial-TR", 9)
                icerik = m.get(anahtar, "Girilmedi")
                for line in textwrap.wrap(icerik, width=95):
                    c.drawString(80, y, line)
                    y -= 12
                y -= 10
            
            y -= 20
            c.line(50, y, 550, y)
            y -= 30
            
            if y < 150:
                c.showPage()
                y = 800
        
        c.save()
        messagebox.showinfo("Başarılı", f"PDF Raporu EXE'nin yanına kaydedildi:\n{os.path.basename(yol)}")
    except Exception as e:
        messagebox.showerror("Hata", f"PDF Oluşturulurken bir hata oluştu: {e}")

# --- ŞİFRE DEĞİŞTİRME PANELİ ---
def sifre_degistir_panel(parent):
    sifre_win = tk.Toplevel(parent)
    sifre_win.title("Şifre Değiştir")
    sifre_win.geometry("300x280")
    if os.path.exists(LOGO_ICO): sifre_win.iconbitmap(LOGO_ICO)
    sifre_win.grab_set()
    
    tk.Label(sifre_win, text="Mevcut Şifre:").pack(pady=(15, 0))
    e_eski = tk.Entry(sifre_win, show="*", justify="center")
    e_eski.pack(pady=5)
    
    tk.Label(sifre_win, text="Yeni Şifre:").pack(pady=(10, 0))
    e_yeni1 = tk.Entry(sifre_win, show="*", justify="center")
    e_yeni1.pack(pady=5)
    
    tk.Label(sifre_win, text="Yeni Şifre (Tekrar):").pack(pady=(10, 0))
    e_yeni2 = tk.Entry(sifre_win, show="*", justify="center")
    e_yeni2.pack(pady=5)

    def onayla():
        ayarlar = ayar_yukle()
        if e_eski.get() != ayarlar["sifre"]:
            messagebox.showerror("Hata", "Mevcut şifre yanlış!", parent=sifre_win)
        elif e_yeni1.get() != e_yeni2.get():
            messagebox.showerror("Hata", "Yeni şifreler eşleşmiyor!", parent=sifre_win)
        else:
            ayarlar["sifre"] = e_yeni1.get()
            ayar_kaydet(ayarlar)
            messagebox.showinfo("Başarılı", "Şifre güncellendi.", parent=sifre_win)
            sifre_win.destroy()

    tk.Button(sifre_win, text="GÜNCELLE", bg="#27ae60", fg="white", command=onayla, width=15).pack(pady=20)

# --- GİRİŞ EKRANI ---
def giris_ekrani():
    def kontrol(event=None):
        ayarlar = ayar_yukle()
        if entry_sifre.get() == ayarlar["sifre"]:
            root_giris.destroy()
            ana_program()
        else:
            messagebox.showerror("Hata", "Hatalı Şifre!")
            entry_sifre.delete(0, tk.END)

    root_giris = tk.Tk()
    root_giris.title("AOB CRM - Giriş")
    if os.path.exists(LOGO_ICO): root_giris.iconbitmap(LOGO_ICO)
    ekran_ortala(root_giris, 300, 180)
    
    tk.Label(root_giris, text="Lütfen Giriş Şifresini Yazın", font=("Arial", 10)).pack(pady=15)
    entry_sifre = tk.Entry(root_giris, show="*", justify="center", font=("Arial", 12))
    entry_sifre.pack(pady=5)
    entry_sifre.bind("<Return>", kontrol)
    entry_sifre.focus_set()
    tk.Button(root_giris, text="SİSTEME GİRİŞ", bg="#2c3e50", fg="white", command=kontrol, width=15).pack(pady=15)
    root_giris.mainloop()

# --- ANA PROGRAM ---
def ana_program():
    global entry_ad, entry_tc, entry_tel, entry_dogum, entry_kayit_t, txt_adres, tablo
    root = tk.Tk()
    root.title("AOB CRM V8.5 - Profesyonel Danışan Takibi")
    if os.path.exists(LOGO_ICO): root.iconbitmap(LOGO_ICO)
    ekran_ortala(root, 1350, 850)
    verileri_yukle()

    # Yardımcı İç Fonksiyonlar
    def tc_kontrol(P): return (P.isdigit() and len(P) <= 11) or P == ""
    vcmd_tc = (root.register(tc_kontrol), '%P')

    def tel_formatla(event):
        if event.keysym == "BackSpace": return
        val = entry_tel.get().replace("(","").replace(")","").replace("-","").replace(" ","")
        if not val.isdigit(): val = "".join(filter(str.isdigit, val))
        if len(val) > 10: val = val[:10]
        yeni = ""
        if len(val) > 0: yeni = "(" + val[:3]
        if len(val) > 3: yeni += ") " + val[3:6]
        if len(val) > 6: yeni += "-" + val[6:]
        entry_tel.delete(0, tk.END); entry_tel.insert(0, yeni)

    def tabloyu_guncelle(liste=None):
        for i in tablo.get_children(): tablo.delete(i)
        veriler = liste if liste is not None else musteriler
        for m in veriler:
            tc_h = str(m.get('TC', "")); tc_m = tc_h[:2] + "*" * (len(tc_h)-2) if len(tc_h) > 2 else tc_h
            tablo.insert('', 'end', values=(m.get('Ad', ""), tc_m, m.get('Tel', ""), m.get('Kayit', "")))

    def karti_goster(event=None):
        secili = tablo.selection()
        if not secili: return
        val = tablo.item(secili[0])['values']
        for m in musteriler:
            if m['Ad'] == val[0]:
                temizle()
                entry_ad.insert(0, m.get('Ad', "")); entry_tc.insert(0, m.get('TC', ""))
                entry_tel.insert(0, m.get('Tel', "")); entry_dogum.set_date(m.get('Dogum', datetime.date.today()))
                entry_kayit_t.set_date(m.get('Kayit', datetime.date.today())); txt_adres.insert("1.0", m.get('Adres', ""))
                for k, t_obj in kocluk_kutulari.items(): t_obj.insert("1.0", m.get(k, ""))
                break

    def temizle():
        entry_ad.delete(0, tk.END); entry_tc.delete(0, tk.END); entry_tel.delete(0, tk.END)
        txt_adres.delete("1.0", tk.END); entry_kayit_t.set_date(datetime.date.today())
        for t in kocluk_kutulari.values(): t.delete("1.0", tk.END)

    def sil_islem():
        secili = tablo.selection()
        if not secili: return
        if messagebox.askyesno("Onay", "Kaydı silmek istediğinize emin misiniz?"):
            val = tablo.item(secili[0])['values']
            global musteriler
            musteriler = [m for m in musteriler if m['Ad'] != val[0]]
            verileri_kaydet(); tabloyu_guncelle(); temizle()

    def kaydet():
        ad = entry_ad.get().strip()
        if not ad: messagebox.showerror("Hata", "Ad Soyad boş olamaz!"); return
        global musteriler
        musteriler = [m for m in musteriler if m['Ad'] != ad]
        v = {"Ad": ad, "TC": entry_tc.get(), "Tel": entry_tel.get(), "Dogum": entry_dogum.get(), "Kayit": entry_kayit_t.get(), "Adres": txt_adres.get("1.0", tk.END).strip()}
        for k, t_obj in kocluk_kutulari.items(): v[k] = t_obj.get("1.0", tk.END).strip()
        musteriler.append(v); verileri_kaydet(); tabloyu_guncelle(); temizle(); messagebox.showinfo("Bilgi", "Kaydedildi.")

    # --- MENÜ ---
    m_bar = tk.Menu(root); root.config(menu=m_bar)
    d_m = tk.Menu(m_bar, tearoff=0); m_bar.add_cascade(label="İşlemler", menu=d_m)
    d_m.add_command(label="📄 PDF Raporu Al", command=pdf_olustur)
    d_m.add_separator()
    d_m.add_command(label="🔑 Şifre Değiştir", command=lambda: sifre_degistir_panel(root))
    d_m.add_command(label="🚪 Çıkış", command=root.destroy)
    
    h_m = tk.Menu(m_bar, tearoff=0); m_bar.add_cascade(label="Hakkında", menu=h_m)
    def lisans_goster():
        messagebox.showinfo("Lisans", "AOB CRM V8.5\nPetek Cerrahoğlu Adına Lisanslıdır.")
    h_m.add_command(label="ℹ️ Sürüm Bilgisi", command=lisans_goster)

    # --- SOL PANEL ---
    sol = tk.Frame(root, bg="#dff9fb", width=300, padx=15, pady=10); sol.pack(side="left", fill="y"); sol.pack_propagate(False)
    
    # YUVARLAK LOGO PNG
    if os.path.exists(LOGO_PNG):
        try:
            from PIL import Image, ImageTk, ImageOps, ImageDraw
            pil_img = Image.open(LOGO_PNG).convert("RGBA")
            boyut = (180, 180)
            pil_img = pil_img.resize(boyut, Image.Resampling.LANCZOS)
            maske = Image.new('L', boyut, 0); draw = ImageDraw.Draw(maske); draw.ellipse((0, 0) + boyut, fill=255)
            yuvarlak_img = ImageOps.fit(pil_img, boyut, centering=(0.5, 0.5)); yuvarlak_img.putalpha(maske)
            logo_png = ImageTk.PhotoImage(yuvarlak_img)
            lbl_logo = tk.Label(sol, image=logo_png, bg="#dff9fb")
            lbl_logo.image = logo_png; lbl_logo.pack(pady=(10, 5))
        except: pass

    tk.Label(sol, text="DANIŞAN KARTI", bg="#dff9fb", font=("Arial", 12, "bold")).pack(pady=10)
    tk.Label(sol, text="AD SOYAD:", bg="#dff9fb").pack(anchor="w")
    entry_ad = tk.Entry(sol); entry_ad.pack(fill="x", pady=2)
    tk.Label(sol, text="TC KİMLİK:", bg="#dff9fb").pack(anchor="w")
    entry_tc = tk.Entry(sol, validate='key', validatecommand=vcmd_tc); entry_tc.pack(fill="x", pady=2)
    tk.Label(sol, text="TELEFON:", bg="#dff9fb").pack(anchor="w")
    entry_tel = tk.Entry(sol); entry_tel.pack(fill="x", pady=2); entry_tel.bind("<KeyRelease>", tel_formatla)
    tk.Label(sol, text="DOĞUM:", bg="#dff9fb").pack(anchor="w")
    entry_dogum = DateEntry(sol, date_pattern='dd.mm.yyyy'); entry_dogum.pack(fill="x", pady=2)
    tk.Label(sol, text="KAYIT:", bg="#dff9fb").pack(anchor="w")
    entry_kayit_t = DateEntry(sol, date_pattern='dd.mm.yyyy'); entry_kayit_t.pack(fill="x", pady=2)
    tk.Label(sol, text="ADRES:", bg="#dff9fb").pack(anchor="w")
    txt_adres = tk.Text(sol, height=3); txt_adres.pack(fill="x", pady=2)

    tk.Button(sol, text="💾 KAYDET / GÜNCELLE", bg="#27ae60", fg="white", font=("Arial", 9, "bold"), command=kaydet, pady=8).pack(fill="x", pady=10)
    tk.Button(sol, text="🧹 TEMİZLE", bg="#f39c12", fg="white", command=temizle).pack(fill="x", pady=5)

# --- SAĞ PANEL (DARALTILMIŞ) ---
    sag = tk.Frame(root, bg="white", width=450); sag.pack(side="right", fill="y"); sag.pack_propagate(False)
    def sekme_grubu(parent, liste, baslik):
        lf = tk.LabelFrame(parent, text=baslik, bg="white", font=("Arial", 9, "bold")); lf.pack(fill="both", expand=True, padx=5, pady=5)
        bf = tk.Frame(lf, bg="white"); bf.pack(fill="x"); tf = tk.Frame(lf, bg="white"); tf.pack(fill="both", expand=True)
        sayfalar = {}
        for k, isim, rb, ra in liste:
            f = tk.Frame(tf, bg=ra); sayfalar[k] = f
            t = tk.Text(f, font=("Arial", 10), wrap="word"); t.pack(fill="both", expand=True, padx=5, pady=5); kocluk_kutulari[k] = t
            def git(x=k):
                for s in sayfalar.values(): s.pack_forget()
                sayfalar[x].pack(fill="both", expand=True)
            tk.Button(bf, text=isim, bg=rb, font=("Arial", 7), command=git).pack(side="left", fill="x", expand=True)
        list(sayfalar.values())[0].pack(fill="both", expand=True)

    sekme_grubu(sag, [("GIZ","GİZLİLİK","#D6EAF8","#EBF5FB"), ("ANL","ANLAŞMA","#FCF3CF","#FEF9E7"), ("ICE","İÇERİK","#EBDEF0","#F4ECF7")], "📋 ÖN HAZIRLIK")
    sekme_grubu(sag, [("FAR","FARKINDALIK","#D5F5E3","#EAFAF1"), ("SON","SONUÇ","#FDEBD0","#FEF5E9"), ("GUV","GÜVEN","#FADBD8","#FDEDEC")], "✨ ÇIKTILAR")

    # --- ORTA TABLO ---
    orta = tk.Frame(root, bg="#f1f2f6", padx=10); orta.pack(side="left", fill="both", expand=True)
    tk.Label(orta, text="🔍 Arama:", bg="#f1f2f6", font=("Arial", 10, "bold")).pack(pady=(10,0))
    entry_arama = tk.Entry(orta, font=("Arial", 11)); entry_arama.pack(fill="x", pady=5)
    entry_arama.bind("<KeyRelease>", lambda e: tabloyu_guncelle([m for m in musteriler if entry_arama.get().lower() in m.get('Ad', '').lower()]))

    tablo = ttk.Treeview(orta, columns=("A", "T", "L", "K"), show='headings')
    for c, t in zip(("A", "T", "L", "K"), ("Ad Soyad", "TC No (Maskeli)", "Telefon", "Kayıt Tarihi")):
        tablo.heading(c, text=t); tablo.column(c, width=150)
    tablo.pack(fill="both", expand=True, pady=10)
    
    m_sag = tk.Menu(root, tearoff=0); m_sag.add_command(label="🔍 KARTI GÖSTER", command=karti_goster); m_sag.add_command(label="🗑️ KAYDI SİL", command=sil_islem)
    tablo.bind("<Button-3>", lambda e: m_sag.post(e.x_root, e.y_root))
    tablo.bind("<Double-1>", karti_goster)

    tabloyu_guncelle()
    root.mainloop()

if __name__ == "__main__":
    giris_ekrani()