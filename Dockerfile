ARG PYTHON_VERSION
FROM python:${PYTHON_VERSION:-3.8}
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
LABEL version="1.0.0"
LABEL description="Flask app"
EXPOSE 5500
ENTRYPOINT ["python", "app.py"]