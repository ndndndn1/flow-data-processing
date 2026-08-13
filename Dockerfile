FROM python:3.12-slim
WORKDIR /app
COPY src /app/src
ENV PYTHONPATH=/app/src
USER 65532:65532
EXPOSE 8080
CMD ["python", "-m", "career_data_processing.api", "--host", "0.0.0.0", "--port", "8080"]
