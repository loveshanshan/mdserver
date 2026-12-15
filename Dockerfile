FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# 文档目录通过 volume 挂载，容器内不需要提前复制
RUN mkdir -p /app/docs

EXPOSE 8000

CMD ["python", "app.py"]
