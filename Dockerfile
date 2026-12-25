FROM debian:bookworm-slim

ENV PATH="/usr/games:${PATH}"

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
      fortune-mod \
      fortunes-min \
      cowsay \
      netcat-openbsd \
      bash \
      ca-certificates && \
    rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 10001 appuser

WORKDIR /app
COPY wisecow.sh .
RUN chmod +x wisecow.sh && chown -R appuser:appuser /app

USER appuser

EXPOSE 4499

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD bash -c 'exec 3<>/dev/tcp/127.0.0.1/4499 && printf "GET / HTTP/1.0\r\n\r\n" >&3 && head -n 1 <&3 | grep -q "200"' || exit 1

CMD ["./wisecow.sh"]
