FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY deskpet deskpet
COPY web web
COPY pyproject.toml pytest.ini README.md LICENSE ./

EXPOSE 8000
CMD ["python", "-m", "deskpet", "--host", "0.0.0.0", "--no-browser"]
