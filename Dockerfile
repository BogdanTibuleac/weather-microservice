# ---------- Base Image ----------
FROM python:3.11-slim

# ---------- System Timezone ----------
# Install tzdata so ZoneInfo works properly
RUN apt-get update && \
    apt-get install -y --no-install-recommends tzdata && \
    rm -rf /var/lib/apt/lists/*

# Set default timezone (can be overridden via .env)
ENV TZ=Europe/Bucharest

# ---------- Working Directory ----------
WORKDIR /app
ENV PYTHONPATH="/app"

# ---------- Dependencies ----------
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ---------- Copy Project Files ----------
COPY . .

# ---------- Default Command ----------
CMD ["python", "-m", "server.app"]
