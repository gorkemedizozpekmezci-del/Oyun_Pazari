import sqlite3

def init_db():
    conn = sqlite3.connect('data.db')
    cursor = conn.cursor()

    # 1. Kullanıcılar Tablosu (is_admin eklendi)
    cursor.execute('''CREATE TABLE IF NOT EXISTS Kullanicilar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kullanici_adi TEXT UNIQUE NOT NULL,
        sifre TEXT NOT NULL,
        bakiye REAL DEFAULT 5000.0,
        is_admin INTEGER DEFAULT 0)''') # 0: Kullanıcı, 1: Admin

    # 2. Oyunlar / Ürünler Tablosu
    cursor.execute('''CREATE TABLE IF NOT EXISTS Oyunlar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        oyun_adi TEXT NOT NULL,
        urun_adi TEXT NOT NULL,
        fiyat REAL NOT NULL,
        stok INTEGER NOT NULL)''')

    # 3. Siparisler Tablosu (Foreign Key ilişkili)
    cursor.execute('''CREATE TABLE IF NOT EXISTS Siparisler (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kullanici_id INTEGER,
        oyun_id INTEGER,
        tarih TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (kullanici_id) REFERENCES Kullanicilar(id),
        FOREIGN KEY (oyun_id) REFERENCES Oyunlar(id))''')

    # 4. Envanter Tablosu (Foreign Key ilişkili)
    cursor.execute('''CREATE TABLE IF NOT EXISTS Envanter (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kullanici_id INTEGER,
        oyun_id INTEGER,
        alinma_tarihi TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (kullanici_id) REFERENCES Kullanicilar(id),
        FOREIGN KEY (oyun_id) REFERENCES Oyunlar(id))''')

    # Veritabanı boşsa örnek verileri ekle
    cursor.execute('SELECT COUNT(*) FROM Oyunlar')
    if cursor.fetchone()[0] == 0:
        # Örnek Ürünler (Her kategoriye 6 adet)
        oyun_paketleri = [
            # Valorant VP
            ('Valorant VP', '175 VP', 45.0, 100), ('Valorant VP', '740 VP', 170.0, 100),
            ('Valorant VP', '1450 VP', 320.0, 100), ('Valorant VP', '2850 VP', 600.0, 100),
            ('Valorant VP', '5250 VP', 1100.0, 100), ('Valorant VP', '8500 VP', 1750.0, 100),
            # LoL RP
            ('LoL RP', '400 RP', 110.0, 100), ('LoL RP', '815 RP', 215.0, 100),
            ('LoL RP', '1600 RP', 415.0, 100), ('LoL RP', '3125 RP', 790.0, 100),
            ('LoL RP', '5725 RP', 1420.0, 100), ('LoL RP', '9200 RP', 2250.0, 100),
            # Steam Cüzdan
            ('Steam Cüzdan', '100 TL', 100.0, 100), ('Steam Cüzdan', '200 TL', 200.0, 100),
            ('Steam Cüzdan', '300 TL', 300.0, 100), ('Steam Cüzdan', '500 TL', 500.0, 100),
            ('Steam Cüzdan', '750 TL', 750.0, 100), ('Steam Cüzdan', '1000 TL', 1000.0, 100),
            # MLBB Elmas
            ('MLBB Elmas', '50 Elmas', 50.0, 100), ('MLBB Elmas', '250 Elmas', 240.0, 100),
            ('MLBB Elmas', '500 Elmas', 470.0, 100), ('MLBB Elmas', '1000 Elmas', 920.0, 100),
            ('MLBB Elmas', '1500 Elmas', 1350.0, 100), ('MLBB Elmas', '2500 Elmas', 2200.0, 100),
            # CS2 Skin Market
            ('CS2 Skin Market', 'Kasa Anahtarı', 85.0, 1000), ('CS2 Skin Market', 'İsim Etiketi', 35.0, 500),
            ('CS2 Skin Market', 'Takas Sözleşmesi', 45.0, 200), ('CS2 Skin Market', 'Çıkartma Kapsülü', 25.0, 3000),
            ('CS2 Skin Market', 'Anubis Paketi', 150.0, 150), ('CS2 Skin Market', 'Operasyon Kasası', 210.0, 80),
            # KASA Skinleri
            ('KASA', '★ Karambit | Doppler', 15000.0, 1), ('KASA', 'AWP | Asiimov', 3500.0, 5),
            ('KASA', 'AK-47 | Redline', 800.0, 20), ('KASA', 'M4A4 | Howl', 25000.0, 1),
            ('KASA', 'Glock-18 | Fade', 4500.0, 3), ('KASA', 'USP-S | Kill Confirmed', 1200.0, 10)
        ]
        cursor.executemany('INSERT INTO Oyunlar (oyun_adi, urun_adi, fiyat, stok) VALUES (?, ?, ?, ?)', oyun_paketleri)
        
        # Varsayılan Admin Hesabı (Giriş için: kullanıcı: admin, şifre: admin123)
        cursor.execute('INSERT INTO Kullanicilar (kullanici_adi, sifre, bakiye, is_admin) VALUES (?, ?, ?, ?)', 
                       ('admin', 'admin123', 999999.0, 1))
        
        print("Veritabanı başarıyla oluşturuldu ve admin hesabı tanımlandı.")
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()