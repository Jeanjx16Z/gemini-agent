# Gemini LangGraph Agent

API chat berbasis FastAPI + LangGraph + Google Gemini, dikemas dengan Docker.

## Prasyarat

- Docker Desktop (backend WSL 2 di Windows)
- API key Gemini yang terikat ke Gemini API (Google AI Studio)

## Menjalankan

1. Buat file `.env` di root repo (jangan di-commit):

   ```bash
   GOOGLE_API_KEY=isi_api_key_anda
   GEMINI_MODEL=gemini-3.5-flash
   ```

2. Jalankan dengan Docker Compose:

   ```bash
   docker compose up -d --build
   docker compose ps          # tunggu STATUS: healthy
   ```

3. Buka Swagger: http://localhost:8000/docs

### Tanpa Compose (image dari Docker Hub)

```bash
docker run -d --name gemini-agent --env-file .env -p 8000:8000 jeanjeasen/gemini-agent:0.1.0
```

## Endpoint

| Method | Path | Fungsi |
|---|---|---|
| GET | `/health` | Cek status aplikasi (dipakai HEALTHCHECK Docker) |
| POST | `/chat` | Kirim pesan; `thread_id` menentukan memori percakapan |

Contoh:

```bash
curl -s localhost:8000/chat -H "Content-Type: application/json" \
  -d '{"pesan":"Halo, apa itu LangGraph?","thread_id":"t1"}'
```

## Perintah Umum

| Tujuan | Perintah |
|---|---|
| Matikan | `docker compose stop` |
| Hapus container | `docker compose down` |
| Log | `docker compose logs -f agent` |
| Rebuild | `docker compose up -d --build` |
| Push ke Docker Hub | `docker login -u jeanjeasen && docker compose push` |

## Struktur

```
app/graph.py     # Graph LangGraph + Gemini (memori MemorySaver)
app/main.py      # FastAPI: /health, /chat
Dockerfile       # Python 3.12 slim, non-root, healthcheck
compose.yaml     # Service, env_file, port, healthcheck
```

## Catatan

- Memori percakapan disimpan di RAM, sehingga hilang saat container restart.
- API key hanya disuntik saat runtime lewat `env_file`, tidak ada di dalam image.

## Troubleshooting

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `/chat` 502 dengan `429` | Kuota free tier habis | Tunggu 1 menit atau ganti model |
| `/chat` 502 dengan `401` | API key salah atau tidak terikat ke Gemini API | Buat key baru lewat AI Studio |
| `port is already allocated` | Port 8000 terpakai | `ss -ltnp \| grep 8000` |
| `unhealthy` | Aplikasi gagal start | `docker compose logs agent` |
