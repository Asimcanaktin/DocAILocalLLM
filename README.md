# 📄 AI-Powered PDF Analysis & Summarization Service

## 🚀 Proje Vizyonu ve Tanıtım
Bu proje, kurumsal belge yönetim süreçlerini modernize etmek ve hızlandırmak amacıyla geliştirilmiş, **%100 yerel (offline) çalışan** yapay zeka destekli bir akıllı belge analiz platformudur. 

Veri gizliliğinin kritik olduğu kurumsal ortamlarda (bulut tabanlı API'lere veri göndermeden) çalışmak üzere tasarlanmıştır. Sistem, Tesseract OCR motoru ile PDF belgelerindeki metinleri saniyeler içinde dijitalleştirir ve yerel olarak koşan **Llama 3 (Ollama)** büyük dil modeli aracılığıyla belgelerin yapılandırılmış, anlamlı özetlerini çıkarır. Modern ve asenkron (SPA benzeri) web arayüzü sayesinde son kullanıcıya kusursuz bir deneyim sunar.

## 🔄 Temel İş Akış Diyagramı
Sistemin baştan sona veri işleme mimarisi şu şekildedir:

1. **Kullanıcı Etkileşimi:** Kullanıcı, modern web arayüzü (Tailwind CSS) üzerinden PDF dosyasını yükler.
2. **Backend Validasyonu:** Flask sunucusu, dosya formatını (.pdf) ve boyut limitini (Maks 16MB) güvenlik amacıyla doğrular.
3. **Görüntü İşleme:** `pdf2image` kütüphanesi ve Poppler kullanılarak PDF sayfaları RAM üzerinde (diske yazılmadan) yüksek çözünürlüklü görsellere dönüştürülür.
4. **OCR (Metin Çıkarımı):** Tesseract OCR, görsellerdeki Türkçe ve İngilizce (tur+eng) metinleri analiz edip dijital metne çevirir.
5. **Yapay Zeka (LLM) Analizi:** Çıkarılan ham metin, Prompt Engineering teknikleriyle yapılandırılarak yerel Ollama (Llama 3) servisine asenkron olarak iletilir ve özet üretilir.
6. **Sonuç Gösterimi:** Ham metin ve yapay zeka özeti, sayfa yenilenmeden (Fetch API) kullanıcı ekranında eşzamanlı olarak sunulur.

## ⚙️ Kurulum ve Çalıştırma Talimatları
Projeyi geliştirme veya test ortamında ayağa kaldırmak için aşağıdaki adımları izleyiniz:

### Gereksinimler
* Python 3.10 veya üzeri
* Tesseract OCR Windows Binary (Sistem PATH'ine eklenmiş olmalı)
* Poppler Windows Binary (Sistem PATH'ine eklenmiş olmalı)
* Ollama ve yerel `llama3` modeli kurulu olmalı.

### Kurulum Adımları
1. Proje dizininde bir sanal ortam oluşturun ve aktif edin:
   ```bash
   python -m venv venv
   venv\Scripts\activate
