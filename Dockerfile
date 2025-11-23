FROM python:3.11-slim

WORKDIR /app

COPY server.py .

# Expose the port
EXPOSE 5555

# Run the server
CMD ["python", "server.py", "--host", "0.0.0.0", "--port", "5555"]
