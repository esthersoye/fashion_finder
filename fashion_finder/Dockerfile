FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1

#install packages first so this layer is cached
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["flask", "--app", "fashion_finder", "run", "--host=0.0.0.0", "--port=5000"]
