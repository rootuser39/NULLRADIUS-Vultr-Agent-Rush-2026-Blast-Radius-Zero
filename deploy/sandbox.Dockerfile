FROM python:3.12-slim-bookworm
LABEL org.opencontainers.image.title="NULLRADIUS restricted Python workload"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 65534:65534
WORKDIR /tmp
CMD ["python", "-I", "-u", "-c", "print('NULLRADIUS sandbox ready')"]
