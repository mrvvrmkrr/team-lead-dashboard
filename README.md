# Team Lead Management Dashboard

Bu proje, takım liderlerinin günlük iş takibini (Kanban), ekip gelişim süreçlerini, yetkinlik matrislerini, ekip içi ve müdürleriyle yaptıkları 1-1 görüşme notlarını ve liderler toplantısı koordinasyon gündemlerini tek bir yerden yönetmelerini sağlayan modern ve estetik bir yönetim panelidir.

## Önemli Özellikler

- **Açık/Koyu Tema Desteği:** Sağ altta yer alan geçiş anahtarı ile göz yormayan, premium bir Slate/Indigo Açık Tema (Light Mode) ve Koyu Tema (Dark Mode) desteği sunulmuştur. Tercihiniz otomatik olarak tarayıcıda saklanır.
- **Kullanıcı Giriş Ekranı ve Oturum Hatırlama:** Uygulama açılışında şık bir giriş paneli bulunur. Sistem en son giriş yapan kullanıcıyı hatırlar ve tek tıkla doğrudan giriş imkanı sunar (Hızlı Giriş). "Farklı Kullanıcı Girişi" butonuyla yeni bir isim girilebilir. Giriş yapan kullanıcının Adı ve Soyadı sol alttaki profil kısmına yansıtılır ve otomatik avatar oluşturulur.
- **İlk Girişte Yedekleme Onayı:** İlk girişte kullanıcıya verilerin sunucuya yedeklenip yedeklenmeyeceği sorulur. Tercih onaylanırsa veriler sunucuya aktarılır, onaylanmazsa yalnızca yerel tarayıcı belleğinde (`localStorage`) tutulur.
- **Durum Çubuğundan Yedeklemeyi Yönetme:** Sol panelde bağlantının aktif olup olmadığını gösteren bir gösterge bulunur. Bu göstergeye tıklayarak yedekleme onay penceresini dilediğiniz zaman tekrar açabilir, yedeklemeyi devre dışı bırakabilir veya tekrar açabilirsiniz.
- **Sıkıştırılmış (ZIP) Veri Yedekleme:** Verileriniz `data/` klasöründe sıkıştırılmış bir ZIP arşivi (`backup.zip`) olarak depolanır. Bu sayede disk alanı minimum düzeyde tutulur ve yedek kaybı önlenir. Veritabanı (`dashboard.db`) silinse dahi sunucu başlangıçta ZIP arşivini açarak verileri otomatik kurtarır.
- **Dinamik İstatistik Paneli:** Ekranın en üstünde ekibin toplam üye sayısı, iç/dış kaynak dağılımı ve lokasyon bazlı (Ankara, İzmir, Libadiye, Halkalı) anlık durum bilgileri görüntülenir.
- **4-Kolonlu İş Takibi:** Günlük işleri; "Yapılacak", "Yapılıyor", "Tamamlandı" ve "İptal Edildi" kolonlarında durumlarına göre takip edebilirsiniz. Tamamlanan veya iptal edilen işlerin üzeri otomatik çizilir. Tamamlanan işlerde bitiş tarihi ve yeşil başarı ikonu gösterilir.
- **Ekip Gelişim ve Yetkinlik Matrisi:** Ekip üyelerinin rollerini, ürünlerini, güçlü ve gelişmesi gereken alanlarını, OKR hedeflerini ve test yetkinlik puanlarını (1-10) kaydedebilirsiniz.
- **Detaylı 1-1 Notları:** Ekip üyeleriyle yapılan veya müdürünüz/direktörünüzle yaptığınız görüşmeleri tarih ve isim filtreleri eşliğinde kaydedebilir ve geriye dönük arama yapabilirsiniz. "Direktör & Müdür" alanı girilen isimleri dinamik olarak hatırlar ve otomatik tamamlar.

---

## Proje Klasör Yapısı

```text
├── index.html          # Dashboard ana arayüz tasarımı, HTML ve CSS stilleri
├── app.js              # Arayüz mantığı, veri yönetimi, filtreleme ve API senkronizasyonu
├── server.py           # Yerel SQLite veri tabanı (dashboard.db) ve web sunucusu (port 8080)
├── verify.py           # Python kodlarının sözdizimini doğrulamak için doğrulama betiği
├── client_code/        # Anvil arayüz şablonları ve kodları
└── server_code/        # Anvil sunucu-tarafı modülleri
```

---

## Çalıştırma Gereksinimleri ve Başlangıç

Projeyi çalıştırmak için bilgisayarınızda **Python 3** kurulu olması yeterlidir. Herhangi bir harici kütüphane veya veritabanı yüklemesi (`pip install`, `npm install` vb.) gerekmemektedir.

### 1. Yerel Sunucuyu Başlatın
Terminalinizi açıp proje klasörüne gidin ve aşağıdaki komutu çalıştırarak sunucuyu ayağa kaldırın:
```bash
python3 server.py
```
Bu komut, otomatik olarak yerel dizinde `dashboard.db` SQLite veri tabanını oluşturacak ve web sunucusunu **8080** portunda başlatacaktır:
`http://localhost:8080`

### 2. Tarayıcıda Açın
Tarayıcınızın adres çubuğuna `http://localhost:8080` yazarak yönetim paneline erişebilir ve kullanmaya başlayabilirsiniz.
Uygulama açılışında adınızı soyadınızı girerek giriş yapabilirsiniz.

### 3. VS Code Hata Ayıklama (Debugging)
Projede VS Code Chrome debugger ayarları hazırdır. Sunucunuzu çalıştırdıktan sonra VS Code debug sekmesinden **"Launch Chrome against localhost"** seçeneğini seçip hata ayıklama modunu başlatabilirsiniz.

---

## Kod Doğrulama (Verification)
Python kodlarının derlenebilirliğini ve sözdizimini doğrulamak için test betiğini çalıştırabilirsiniz:
```bash
python3 verify.py
```
