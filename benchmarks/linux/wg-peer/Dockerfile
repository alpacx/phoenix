FROM phoenix-linux-test:local
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends iperf3 && rm -rf /var/lib/apt/lists/*
COPY start.sh /usr/local/bin/bench-peer
COPY pq-server.sh /usr/local/bin/bench-pq
ENTRYPOINT ["sh", "/usr/local/bin/bench-peer"]
