#!/bin/sh
set -e
chmod 600 /etc/openvpn/surfshark/credentials.txt
echo "Starting OpenVPN (daemon)..."
openvpn --config /etc/openvpn/surfshark/surfshark.ovpn --daemon

echo "Waiting for tun0 interface..."
for i in $(seq 1 30); do
  if ip addr show tun0 >/dev/null 2>&1; then break; fi
  sleep 1
done

echo "Starting SOCKS5 proxy (interface ready)"
sockd -f /etc/sockd/sockd.conf -N 1 &

echo "Starting web server..."
exec python3 /webserver.py
