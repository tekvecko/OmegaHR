# Použijeme oficiální lehký Python obraz
FROM python:3.9-slim

# Nastavíme pracovní adresář
WORKDIR /app

# Zkopírujeme seznam knihoven a nainstalujeme je
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Zkopírujeme zbytek aplikace
COPY . .

# Otevřeme port 8080
EXPOSE 8080

# Spustíme produkční server (Gunicorn) místo testovacího Flasku
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8080", "omega_hr_final:app"]
