import os
import requests
from flask import Flask, request, jsonify
from pdf2image import convert_from_bytes
from PIL import Image
import pytesseract

# 1. YOL AYARLARI (POPPLER VE TESSERACT)
current_dir = os.path.dirname(os.path.abspath(__file__))
poppler_path = os.path.join(current_dir, 'poppler-26.02.0', 'Library', 'bin')
os.environ['PATH'] = poppler_path + os.pathsep + os.environ['PATH']

pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# 2. FLASK UYGULAMASI BAŞLATMA
app = Flask(__name__)
app.json.ensure_ascii = False
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB dosya limiti

# 3. KULLANICI ARAYÜZÜ (HTML TASARIMI - MAVİ GRADİENT VE MODERN UI)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DocAI - Kurumsal PDF OCR ve Yapay Zeka Analiz Platformu</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
</head>
<body class="bg-gradient-to-br from-sky-50 via-blue-50 to-indigo-100 text-slate-800 font-sans min-h-screen flex flex-col justify-between">

    <header class="bg-white/80 backdrop-blur-md border-b border-slate-200/50 sticky top-0 z-50 shadow-sm">
        <div class="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
            <div class="flex items-center space-x-3">
                <div class="bg-blue-600 text-white p-2 rounded-lg shadow-md shadow-blue-200">
                    <i class="fa-solid fa-brain text-xl"></i>
                </div>
                <span class="text-xl font-bold bg-gradient-to-r from-blue-700 to-indigo-700 bg-clip-text text-transparent">DocAI Studio</span>
            </div>
            <div class="text-sm font-medium text-slate-500">
                <span class="bg-emerald-50 text-emerald-600 px-3 py-1 rounded-full border border-emerald-200 inline-flex items-center gap-1.5 shadow-sm">
                    <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span> Lokal LLM Aktif
                </span>
            </div>
        </div>
    </header>

    <main class="max-w-6xl mx-auto px-6 py-12 flex-grow w-full">
        <div class="text-center max-w-2xl mx-auto mb-10">
            <h1 class="text-3xl font-extrabold text-slate-900 tracking-tight sm:text-4xl mb-3 drop-shadow-sm">
                Yapay Zeka Destekli PDF Analitiği
            </h1>
            <p class="text-slate-600 text-base">
                PDF dokümanlarınızı yükleyin; OCR motoruyla metne dönüştürelim ve yerel Llama 3 ile saniyeler içinde özetini çıkaralım.
            </p>
        </div>

        <div class="bg-white/90 backdrop-blur-sm rounded-2xl shadow-xl border border-white/50 p-8 max-w-2xl mx-auto">
            <form id="uploadForm" class="space-y-6">
                <div class="border-2 border-dashed border-blue-200 rounded-xl p-8 text-center hover:border-blue-500 hover:bg-blue-50/50 transition-all cursor-pointer relative group">
                    <input type="file" id="pdfFile" name="pdf" accept=".pdf" required class="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10">
                    <div class="flex flex-col items-center space-y-3">
                        <div class="w-16 h-16 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center group-hover:scale-110 transition-transform shadow-inner">
                            <i class="fa-solid fa-cloud-arrow-up text-2xl"></i>
                        </div>
                        <div class="text-slate-700 font-medium">
                            PDF dosyanızı buraya sürükleyin ya da <span class="text-blue-600 underline">bilgisayardan seçin</span>
                        </div>
                        <p class="text-xs text-slate-400">Maksimum dosya boyutu: 16MB</p>
                        <span id="fileNameDisplay" class="text-xs font-semibold text-blue-700 bg-blue-100 px-3 py-1 rounded-md hidden shadow-sm"></span>
                    </div>
                </div>

                <button type="submit" id="submitBtn" class="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-semibold py-3.5 px-6 rounded-xl shadow-lg shadow-blue-200/50 transition-all flex items-center justify-center space-x-2">
                    <i class="fa-solid fa-wand-magic-sparkles"></i>
                    <span>Analizi Başlat</span>
                </button>
            </form>
        </div>

        <div id="loadingArea" class="hidden text-center py-12">
            <div class="inline-block animate-spin rounded-full h-10 w-10 border-4 border-blue-600 border-t-transparent mb-4"></div>
            <p class="text-slate-700 font-medium animate-pulse">Doküman taranıyor ve yapay zeka tarafından özetleniyor, lütfen bekleyin...</p>
        </div>

        <div id="resultArea" class="hidden mt-12 grid grid-cols-1 md:grid-cols-2 gap-8">
            <div class="bg-white/95 rounded-2xl shadow-xl border border-emerald-100 p-6 flex flex-col">
                <div class="flex items-center justify-between mb-4 pb-3 border-b border-slate-100">
                    <h3 class="font-bold text-slate-800 flex items-center gap-2 text-lg">
                        <i class="fa-solid fa-robot text-emerald-600"></i> Yapay Zeka Özeti
                    </h3>
                    <span class="text-xs bg-emerald-100 text-emerald-800 font-semibold px-2.5 py-1 rounded-md shadow-sm">Llama 3</span>
                </div>
                <div id="summaryResult" class="bg-emerald-50/50 border border-emerald-100/50 p-4 rounded-xl text-slate-700 text-sm leading-relaxed whitespace-pre-wrap flex-grow max-h-96 overflow-y-auto"></div>
            </div>

            <div class="bg-white/95 rounded-2xl shadow-xl border border-slate-100 p-6 flex flex-col">
                <div class="flex items-center justify-between mb-4 pb-3 border-b border-slate-100">
                    <h3 class="font-bold text-slate-800 flex items-center gap-2 text-lg">
                        <i class="fa-solid fa-file-lines text-blue-600"></i> Çıkarılan Ham Metin
                    </h3>
                    <span class="text-xs bg-slate-100 text-slate-600 font-semibold px-2.5 py-1 rounded-md shadow-sm">Tesseract OCR</span>
                </div>
                <div id="textResult" class="bg-slate-50/50 border border-slate-200/50 p-4 rounded-xl text-slate-600 text-xs font-mono leading-relaxed whitespace-pre-wrap flex-grow max-h-96 overflow-y-auto"></div>
            </div>
        </div>
    </main>

    <footer class="bg-transparent py-6 mt-12">
        <div class="max-w-7xl mx-auto px-6 text-center text-xs text-slate-500 font-medium">
            Mersin Üniversitesi Bilgisayar Mühendisliği Staj Projesi &bull; Lokal LLM & OCR Servisi
        </div>
    </footer>

    <script>
        const fileInput = document.getElementById('pdfFile');
        const fileNameDisplay = document.getElementById('fileNameDisplay');

        fileInput.addEventListener('change', function() {
            if(fileInput.files.length > 0) {
                fileNameDisplay.textContent = "Seçilen Dosya: " + fileInput.files[0].name;
                fileNameDisplay.classList.remove('hidden');
            }
        });

        document.getElementById('uploadForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            if (fileInput.files.length === 0) return;

            const formData = new FormData();
            formData.append('pdf', fileInput.files[0]);

            const btn = document.getElementById('submitBtn');
            const loadingArea = document.getElementById('loadingArea');
            const resultArea = document.getElementById('resultArea');

            btn.disabled = true;
            btn.classList.add('opacity-50', 'cursor-not-allowed');
            loadingArea.classList.remove('hidden');
            resultArea.classList.add('hidden');

            try {
                const response = await fetch('/ocr', {
                    method: 'POST',
                    body: formData
                });
                const data = await response.json();

                if(data.success) {
                    document.getElementById('summaryResult').innerText = data.summary;
                    document.getElementById('textResult').innerText = data.text;
                    resultArea.classList.remove('hidden');
                    resultArea.scrollIntoView({ behavior: 'smooth' });
                } else {
                    alert('Hata: ' + data.error);
                }
            } catch (err) {
                alert('Sunucu bağlantısı sırasında bir hata oluştu veya işlem zaman aşımına uğradı!');
            } finally {
                btn.disabled = false;
                btn.classList.remove('opacity-50', 'cursor-not-allowed');
                loadingArea.classList.add('hidden');
            }
        });
    </script>
</body>
</html>
"""

# 4. YARDIMCI FONKSİYON: LOKAL LLM İLE ÖZETLEME
def summarize_with_local_llm(text):
    prompt = f"Aşağıdaki metni dikkatlice oku ve en önemli ana hatlarıyla Türkçe olarak kısa ve net bir şekilde özetle:\n\n{text}"
    try:
        # Timeout eklendi, böylece Ollama takılırsa 40 dakika beklemez, 2 dakika (120 sn) sonra hata fırlatır.
        response = requests.post('http://localhost:11434/api/generate', json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }, timeout=120)
        
        if response.status_code == 200:
            return response.json().get('response', 'Özet üretilemedi.')
        else:
            return "Lokal LLM yanıt vermedi (Durum Kodu Hatalı)."
    except requests.exceptions.Timeout:
        return "Bağlantı hatası: Ollama (LLM) modeli zaman aşımına uğradı. (2 Dakika doldu)"
    except Exception as e:
        return f"Bağlantı hatası: {str(e)}"

# 5. ROTASYONLAR (ROUTER)
@app.route('/', methods=['GET'])
def index():
    """Ana sayfa - Tasarımı döndürür"""
    return HTML_TEMPLATE

@app.route('/ocr', methods=['POST'])
def ocr_pdf():
    """PDF yükle, OCR yap ve LLM ile özetle (Log destekli)"""
    if 'pdf' not in request.files:
        return jsonify({'error': 'PDF dosyası gerekli'}), 400
    
    pdf_file = request.files['pdf']
    if pdf_file.filename == '':
        return jsonify({'error': 'Dosya seçilmedi'}), 400
    
    try:
        print("\n" + "="*50)
        print("1. AŞAMA: PDF dosyası alındı, resme çevriliyor...")
        pdf_bytes = pdf_file.read()
        images = convert_from_bytes(pdf_bytes)
        print(f"--> Başarılı: PDF toplam {len(images)} sayfa olarak algılandı.")
        
        extracted_text = ""
        for page_num, image in enumerate(images, 1):
            print(f"2. AŞAMA: Sayfa {page_num} için OCR (Metin Çıkarma) yapılıyor...")
            text = pytesseract.image_to_string(image, lang='tur+eng')
            extracted_text += f"\n--- Sayfa {page_num} ---\n{text}"
            print(f"--> Sayfa {page_num} okuması bitti.")
        
        print("3. AŞAMA: Metin çıkarıldı. Şimdi Lokal LLM'e (Ollama) özet için gönderiliyor...")
        ai_summary = summarize_with_local_llm(extracted_text)
        
        print("4. AŞAMA: İşlem tamamlandı, veriler tarayıcıya (arayüze) gönderiliyor.")
        print("="*50 + "\n")

        return jsonify({
            'success': True,
            'text': extracted_text,
            'summary': ai_summary,
            'page_count': len(images)
        })
    
    except Exception as e:
        print(f"\n!!! HATA OLUŞTU !!!\nDetay: {str(e)}\n")
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Servisi kontrol et"""
    return jsonify({'status': 'Çalışıyor'})

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)