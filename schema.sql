CREATE TABLE Kullanicilar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici_adi TEXT NOT NULL UNIQUE,
    sifre TEXT NOT NULL,
    bakiye REAL DEFAULT 1000.0
);

CREATE TABLE Oyunlar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    oyun_adi TEXT NOT NULL,
    urun_adi TEXT NOT NULL,
    fiyat REAL NOT NULL,
    stok INTEGER NOT NULL
);

CREATE TABLE Siparisler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici_id INTEGER,
    oyun_id INTEGER,
    tarih DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (kullanici_id) REFERENCES Kullanicilar(id),
    FOREIGN KEY (oyun_id) REFERENCES Oyunlar(id)
);