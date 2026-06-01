FROM python:3.12
WORKDIR /app
COPY requirements.txt .
RUN pip install --default-timeout=100 -i https://mirror.sjtu.edu.cn/pypi/web/simple--upgrade pip
RUN pip install --default-timeout=100 -i https://mirror.sjtu.edu.cn/pypi/web/simple -r requirements.txt --no-cache-dir
RUN pip install --default-timeout=100 -i https://mirror.sjtu.edu.cn/pypi/web/simple gunicorn
COPY . .
RUN apt-get update && apt-get install -y postgresql-client
RUN chmod +x entrypoint.sh
ENTRYPOINT ["./entrypoint.sh"]
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "foodgram_backend.wsgi"]