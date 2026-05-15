from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import io
import base64
import os
import random
from datetime import datetime

app = Flask(__name__)
# Oturum yönetimi için gizli anahtar
app.secret_key = 'gorkem_ediz_ozpekmezci_ozel_anahtar'
DB_PATH = 'data.db'

def get_db():
    """SQLite veritabanına bağlantı sağlar."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# ---------------------------------------------------------
# MARKET VE ANA SAYFA
# ---------------------------------------------------------

@app.route('/')
def index():
    q = request.args.get('q', '')
    conn = get_db()
    
    if q:
        query = "SELECT * FROM Oyunlar WHERE urun_adi LIKE ? OR oyun_adi LIKE ?"
        urunler = conn.execute(query, ('%'+q+'%', '%'+q+'%')).fetchall()
    else:
        urunler = conn.execute('SELECT * FROM Oyunlar').fetchall()
    
    kullanici = None
    if 'user_id' in session:
        kullanici = conn.execute('SELECT * FROM Kullanicilar WHERE id = ?', (session['user_id'],)).fetchone()
    
    conn.close()
    return render_template('index.html', urunler=urunler, kullanici=kullanici)

@app.route('/kategori/<kategori_adi>')
def kategori_filtrele(kategori_adi):
    conn = get_db()
    urunler = conn.execute('SELECT * FROM Oyunlar WHERE oyun_adi = ?', (kategori_adi,)).fetchall()
    
    kullanici = None
    if 'user_id' in session:
        kullanici = conn.execute('SELECT * FROM Kullanicilar WHERE id = ?', (session['user_id'],)).fetchone()
    
    conn.close()
    return render_template('index.html', urunler=urunler, kullanici=kullanici)

# ---------------------------------------------------------
# CS KASA AÇMA SİSTEMİ
# ---------------------------------------------------------

@app.route('/hizli_kasa_ac')
def hizli_kasa_ac():
    if 'user_id' not in session:
        flash('Kasa açmak için giriş yapmalısınız.', 'warning')
        return redirect(url_for('login'))

    conn = get_db()
    kullanici = conn.execute('SELECT * FROM Kullanicilar WHERE id = ?', (session['user_id'],)).fetchone()

    kasa_fiyati = 100

    if kullanici['bakiye'] >= kasa_fiyati:
        kasa_esyalari = conn.execute("SELECT * FROM Oyunlar WHERE oyun_adi = 'KASA'").fetchall()
        
        if not kasa_esyalari:
            flash('Sistemde KASA eşyası bulunamadı! Lütfen database.py dosyasını çalıştırın.', 'danger')
            conn.close()
            return redirect(url_for('index'))

        # Bakiyeyi Düş
        yeni_bakiye = kullanici['bakiye'] - kasa_fiyati
        conn.execute('UPDATE Kullanicilar SET bakiye = ? WHERE id = ?', (yeni_bakiye, kullanici['id']))
        session['bakiye'] = yeni_bakiye

        # Gerçekçi Şans
        agirliklar = [100000 / max(1, esya['fiyat']) for esya in kasa_esyalari]
        secilen_esya = random.choices(kasa_esyalari, weights=agirliklar, k=1)[0]

        # --- ENVANTERE EKLEME KISMI ---
        su_an = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn.execute('INSERT INTO Siparisler (kullanici_id, oyun_id, tarih) VALUES (?, ?, ?)', 
                     (kullanici['id'], secilen_esya['id'], su_an))
        conn.commit()

        flash(f'🎰 TEBRİKLER! Kasadan {secilen_esya["urun_adi"]} çıktı!', 'success')
        conn.close()
        return redirect(url_for('envanter'))
    else:
        flash('Bakiyeniz yetersiz!', 'danger')
        conn.close()
        return redirect(url_for('index'))

# ---------------------------------------------------------
# SEPET SİSTEMİ
# ---------------------------------------------------------

@app.route('/sepete_ekle/<int:urun_id>')
def sepete_ekle(urun_id):
    if 'user_id' not in session:
        flash('Sepete eklemek için giriş yapmalısınız.', 'warning')
        return redirect(url_for('login'))
    
    sepet = session.get('sepet', [])
    sepet.append(urun_id)
    session['sepet'] = sepet
    flash('Ürün sepete eklendi!', 'success')
    return redirect(url_for('index'))

@app.route('/sepetim')
def sepetim():
    if 'user_id' not in session: return redirect(url_for('login'))
    sepet_urunler = []
    toplam_fiyat = 0
    conn = get_db()
    if 'sepet' in session and session['sepet']:
        for urun_id in session['sepet']:
            urun = conn.execute('SELECT * FROM Oyunlar WHERE id = ?', (urun_id,)).fetchone()
            if urun:
                sepet_urunler.append(urun)
                toplam_fiyat += urun['fiyat']
    
    kullanici = conn.execute('SELECT * FROM Kullanicilar WHERE id = ?', (session['user_id'],)).fetchone()
    conn.close()
    return render_template('sepet.html', urunler=sepet_urunler, toplam=toplam_fiyat, kullanici=kullanici)

@app.route('/sepetten_cikar/<int:urun_id>')
def sepetten_cikar(urun_id):
    if 'sepet' in session:
        sepet_listesi = list(session['sepet'])
        if urun_id in sepet_listesi:
            sepet_listesi.remove(urun_id)
            session['sepet'] = sepet_listesi
            flash('Ürün sepetten çıkarıldı.', 'info')
    return redirect(url_for('sepetim'))

@app.route('/sepeti_bosalt')
def sepeti_bosalt():
    session.pop('sepet', None)
    flash('Sepetiniz temizlendi.', 'info')
    return redirect(url_for('sepetim'))

@app.route('/sepet_onayla')
def sepet_onayla():
    if 'user_id' not in session or 'sepet' not in session or not session['sepet']:
        return redirect(url_for('index'))
    
    conn = get_db()
    kullanici = conn.execute('SELECT * FROM Kullanicilar WHERE id = ?', (session['user_id'],)).fetchone()
    
    toplam_fiyat = 0
    alinacaklar = []
    for urun_id in session['sepet']:
        urun = conn.execute('SELECT * FROM Oyunlar WHERE id = ?', (urun_id,)).fetchone()
        if urun:
            toplam_fiyat += urun['fiyat']
            alinacaklar.append(urun)
            
    if kullanici['bakiye'] >= toplam_fiyat:
        yeni_bakiye = kullanici['bakiye'] - toplam_fiyat
        conn.execute('UPDATE Kullanicilar SET bakiye = ? WHERE id = ?', (yeni_bakiye, kullanici['id']))
        
        su_an = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for urun in alinacaklar:
            conn.execute('UPDATE Oyunlar SET stok = stok - 1 WHERE id = ?', (urun['id'],))
            conn.execute('INSERT INTO Siparisler (kullanici_id, oyun_id, tarih) VALUES (?, ?, ?)', (kullanici['id'], urun['id'], su_an))
        
        conn.commit()
        session['bakiye'] = yeni_bakiye 
        session.pop('sepet', None) 
        flash('Satın alma başarılı!', 'success')
        conn.close()
        return redirect(url_for('envanter'))
    else:
        flash('Bakiyeniz yetersiz!', 'danger')
        conn.close()
        return redirect(url_for('sepetim'))

# ---------------------------------------------------------
# ENVANTER
# ---------------------------------------------------------

@app.route('/envanter')
def envanter():
    if 'user_id' not in session: return redirect(url_for('login'))
    conn = get_db()
    siparisler = conn.execute('''
        SELECT Siparisler.tarih, Oyunlar.oyun_adi, Oyunlar.urun_adi, Oyunlar.fiyat 
        FROM Siparisler 
        JOIN Oyunlar ON Siparisler.oyun_id = Oyunlar.id 
        WHERE Siparisler.kullanici_id = ? ORDER BY Siparisler.id DESC''', (session['user_id'],)).fetchall()
    
    kullanici = conn.execute('SELECT * FROM Kullanicilar WHERE id = ?', (session['user_id'],)).fetchone()
    conn.close()
    return render_template('envanter.html', siparisler=siparisler, kullanici=kullanici)

# ---------------------------------------------------------
# ADMİN PANELİ VE CRUD
# ---------------------------------------------------------

@app.route('/admin')
def admin_panel():
    if not session.get('is_admin'): return redirect(url_for('index'))
    conn = get_db()
    urunler = conn.execute('SELECT * FROM Oyunlar').fetchall()
    kullanici = conn.execute('SELECT * FROM Kullanicilar WHERE id = ?', (session['user_id'],)).fetchone()
    conn.close()
    return render_template('admin.html', urunler=urunler, kullanici=kullanici)

@app.route('/admin/ekle', methods=['GET', 'POST'])
def urun_ekle():
    if not session.get('is_admin'): return redirect(url_for('index'))
    conn = get_db()
    kullanici = conn.execute('SELECT * FROM Kullanicilar WHERE id = ?', (session['user_id'],)).fetchone()
    if request.method == 'POST':
        conn.execute('INSERT INTO Oyunlar (oyun_adi, urun_adi, fiyat, stok) VALUES (?, ?, ?, ?)',
                     (request.form['oyun_adi'], request.form['urun_adi'], request.form['fiyat'], request.form['stok']))
        conn.commit()
        conn.close()
        return redirect(url_for('admin_panel'))
    conn.close()
    return render_template('urun_ekle.html', kullanici=kullanici)

@app.route('/admin/duzenle/<int:id>', methods=['GET', 'POST'])
def urun_guncelle(id):
    if not session.get('is_admin'): return redirect(url_for('index'))
    conn = get_db()
    kullanici = conn.execute('SELECT * FROM Kullanicilar WHERE id = ?', (session['user_id'],)).fetchone()
    if request.method == 'POST':
        conn.execute('UPDATE Oyunlar SET fiyat = ?, stok = ? WHERE id = ?', 
                     (request.form['fiyat'], request.form['stok'], id))
        conn.commit()
        conn.close()
        return redirect(url_for('admin_panel'))
    
    urun = conn.execute('SELECT * FROM Oyunlar WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('urun_duzenle.html', urun=urun, kullanici=kullanici)

@app.route('/admin/sil/<int:id>')
def urun_sil(id):
    if not session.get('is_admin'): return redirect(url_for('index'))
    conn = get_db()
    conn.execute('DELETE FROM Oyunlar WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_panel'))

# ---------------------------------------------------------
# İSTATİSTİKLER
# ---------------------------------------------------------

@app.route('/admin/istatistikler')
def istatistikler():
    if not session.get('is_admin'): return redirect(url_for('index'))
    conn = get_db()
    df = pd.read_sql_query("SELECT oyun_adi, fiyat, stok FROM Oyunlar", conn)
    kullanici = conn.execute('SELECT * FROM Kullanicilar WHERE id = ?', (session['user_id'],)).fetchone()
    conn.close()
    
    if df.empty: return redirect(url_for('admin_panel'))

    plt.figure(figsize=(10, 5))
    plt.style.use('dark_background')
    df.groupby('oyun_adi')['stok'].sum().plot(kind='bar', color='#ff4b2b')
    plt.title('Oyun Bazlı Stok Durumu')
    plt.ylabel('Stok Miktarı')
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    grafik = base64.b64encode(buf.getvalue()).decode('utf-8')
    plt.close()

    return render_template('istatistikler.html', grafik=grafik, ortalama=round(np.mean(df['fiyat']), 2), toplam_stok=np.sum(df['stok']), kullanici=kullanici)

# ---------------------------------------------------------
# GİRİŞ VE KAYIT SİSTEMİ
# ---------------------------------------------------------

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        conn = get_db()
        user = conn.execute('SELECT * FROM Kullanicilar WHERE kullanici_adi = ? AND sifre = ?', 
                            (request.form['kullanici_adi'], request.form['sifre'])).fetchone()
        conn.close()
        
        if user:
            session.update({
                'user_id': user['id'],
                'kullanici_adi': user['kullanici_adi'],
                'is_admin': user['is_admin'],
                'bakiye': user['bakiye']
            })
            return redirect(url_for('index'))
        else:
            flash('Giriş başarısız!', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        conn = get_db()
        try:
            conn.execute('INSERT INTO Kullanicilar (kullanici_adi, sifre, is_admin, bakiye) VALUES (?, ?, 0, 5000)',
                         (request.form['kullanici_adi'], request.form['sifre']))
            conn.commit()
            flash('Kayıt başarılı!', 'success')
            return redirect(url_for('login'))
        except:
            flash('Bu kullanıcı adı alınmış.', 'danger')
        finally:
            conn.close()
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)