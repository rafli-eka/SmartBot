# SmartBot — Chatbot AI berbasis Flask

SmartBot adalah chatbot website dengan backend Python Flask, database SQLite, Tailwind CSS, dan OpenAI Responses API.

## Fitur
- Chat AI dengan konteks percakapan terbaru.
- Riwayat percakapan tersimpan di SQLite.
- Membuat percakapan baru.
- Tampilan responsif menggunakan Tailwind CSS.
- API key disimpan di file `.env`, bukan di browser.

## Persyaratan
- Python 3.10 atau lebih baru
- Koneksi internet
- OpenAI API key dan akses API yang memiliki billing/kredit sesuai akun

## Instalasi di Windows
Buka terminal/CMD pada folder proyek:

```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Buka file `.env`, lalu isi `OPENAI_API_KEY` dengan API key milik Anda. Jangan membagikan file `.env` atau mengunggahnya ke GitHub.

Jalankan:

```bash
python app.py
```

Buka browser ke `http://127.0.0.1:5000`.

## Instalasi di macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Isi API key di `.env`, kemudian:

```bash
python app.py
```

## Cara kerja
1. Browser mengirim pesan ke endpoint `POST /api/chats/<id>/messages`.
2. Flask menyimpan pesan pengguna ke SQLite.
3. `ai.py` mengirim riwayat percakapan terbaru ke OpenAI Responses API.
4. Jawaban AI disimpan ke SQLite lalu dikirim ke browser.

## Struktur folder

```text
SmartBot/
├── app.py
├── ai.py
├── db.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── smartbot.db       # dibuat otomatis saat aplikasi berjalan
├── templates/
│   └── index.html
└── static/
    ├── app.js
    └── style.css
```

## Catatan penting
- Tailwind CSS dimuat melalui CDN agar mudah dicoba. Untuk produksi, sebaiknya gunakan Tailwind CLI/build.
- `FLASK_DEBUG=1` hanya untuk pengembangan. Matikan debug saat deployment.
- Contoh ini belum memiliki autentikasi pengguna, pembatasan penggunaan, atau proteksi CSRF. Tambahkan sebelum dipublikasikan ke internet.
- Jangan menaruh API key di JavaScript atau HTML.
- Jika API mengembalikan error, periksa API key, akses model, saldo/billing, dan koneksi internet.
