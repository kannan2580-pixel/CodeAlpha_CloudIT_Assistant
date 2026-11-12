# Production Deployment Guide: AI Cloud & IT Support Assistant

Comprehensive guide for deploying the AI Cloud & IT Support Assistant in production environments.

---

## 1. System Architecture & Prerequisites

- **Python Version**: Python 3.10, 3.11, 3.12, or 3.13
- **Hardware Footprint**:
  - RAM: ~120 – 250 MB working memory (comfortably fits on an 8 GB machine)
  - CPU: 2+ cores recommended
  - Storage: < 500 MB (knowledge base + SQLite database + uploaded files)
- **Dependencies**: Pure Python standard library + Scikit-learn, NumPy, and Flask. Zero paid cloud services required.

---

## 2. Environment Variables Configuration

Create a production `.env` file from `.env.example`:

```bash
# Core Application Settings
FLASK_ENV=production
SECRET_KEY=generate_a_secure_random_64_character_hex_key_here
PORT=5000
HOST=127.0.0.1

# Document Upload Limits
MAX_CONTENT_LENGTH=5242880  # 5 MB in bytes

# Optional External LLM Integration (Fallback to native synthesizer if unset)
LLM_PROVIDER=grounded_retrieval
# OPENAI_API_KEY=sk-...
# GEMINI_API_KEY=AIzaSy...
# ANTHROPIC_API_KEY=sk-ant-...
# OLLAMA_HOST=http://localhost:11434
```

To generate a cryptographically strong secret key:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## 3. Production Deployment on Windows (Waitress)

[Waitress](https://docs.pylonsproject.org/projects/waitress/en/latest/) is a production-quality pure-Python WSGI server designed specifically for Windows and Unix environments.

### Step 1: Install Waitress in virtual environment
```powershell
.\venv\Scripts\pip install waitress
```

### Step 2: Test WSGI Launch
```powershell
$env:FLASK_ENV="production"
.\venv\Scripts\python.exe wsgi.py
```

### Step 3: Run as a Background Windows Service (NSSM)
To keep the application running continuously across reboots:
```powershell
# 1. Download NSSM (Non-Sucking Service Manager)
# 2. Install the Windows service:
nssm install CloudSupportAssistant "E:\chatbot 2\cloud-support-assistant\venv\Scripts\python.exe" "E:\chatbot 2\cloud-support-assistant\wsgi.py"
nssm set CloudSupportAssistant AppDirectory "E:\chatbot 2\cloud-support-assistant"
nssm set CloudSupportAssistant Start SERVICE_AUTO_START
nssm start CloudSupportAssistant
```

---

## 4. Production Deployment on Linux (Gunicorn + Systemd + Nginx)

### Step 1: System Package Prerequisites
```bash
sudo apt update && sudo apt install -y python3-venv python3-pip nginx
```

### Step 2: Virtual Environment Setup
```bash
cd /opt/cloud-support-assistant
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn
```

### Step 3: Create Systemd Service Unit
Create `/etc/systemd/system/cloud-assistant.service`:
```ini
[Unit]
Description=AI Cloud & IT Support Assistant WSGI Service
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/cloud-support-assistant
Environment="PATH=/opt/cloud-support-assistant/venv/bin"
EnvironmentFile=/opt/cloud-support-assistant/.env
ExecStart=/opt/cloud-support-assistant/venv/bin/gunicorn \
    --workers 3 \
    --threads 2 \
    --bind 127.0.0.1:5000 \
    --access-logfile /var/log/cloud-assistant-access.log \
    --error-logfile /var/log/cloud-assistant-error.log \
    wsgi:app

Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable cloud-assistant
sudo systemctl start cloud-assistant
sudo systemctl status cloud-assistant
```

### Step 4: Configure Nginx as Reverse Proxy
Create `/etc/nginx/sites-available/cloud-assistant`:
```nginx
server {
    listen 80;
    server_name support.example.com;

    client_max_body_size 5M;

    # Static assets caching
    location /static/ {
        alias /opt/cloud-support-assistant/static/;
        expires 7d;
        add_header Cache-Control "public, no-transform";
    }

    # Proxy all dynamic requests to Flask WSGI backend
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 60s;
        proxy_connect_timeout 60s;
    }
}
```

Enable site and reload Nginx:
```bash
sudo ln -s /etc/nginx/sites-available/cloud-assistant /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## 5. Docker Containerization (Optional)

### `Dockerfile`
```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt waitress

COPY . .

ENV FLASK_ENV=production
ENV PORT=5000
ENV HOST=0.0.0.0

EXPOSE 5000

CMD ["python", "wsgi.py"]
```

### Build & Run
```bash
docker build -t cloud-support-assistant:2.0.0 .
docker run -d -p 5000:5000 -v $(pwd)/data:/app/data --name cloud-assistant cloud-support-assistant:2.0.0
```

---

## 6. Health Check Monitoring Endpoint

The application provides a production health check endpoint at `/health` and `/api/health`:

```bash
curl http://127.0.0.1:5000/health
```

Example JSON response:
```json
{
  "status": "healthy",
  "version": "2.0.0",
  "database": "connected",
  "engine": "ready",
  "uptime_seconds": 3600.5,
  "memory_mb": 142.3,
  "uploaded_documents": 2,
  "conversations_count": 14
}
```

---

## 7. Security Hardening Checklist

- [x] `debug=False` enforced in `ProductionConfig`.
- [x] Secure `SECRET_KEY` loaded from environment.
- [x] SQLite database in WAL mode with connection timeouts and transactions.
- [x] Strict file upload validation: `.pdf`, `.txt`, `.md` only; max 5 MB; magic bytes checked.
- [x] Path traversal prevention via `os.path.realpath` boundary verification.
- [x] Zero credential requests and zero remote command execution.
- [x] Safe command badging on all diagnostic output.
- [x] HTML escaping on all rendered message contents to eliminate XSS.

