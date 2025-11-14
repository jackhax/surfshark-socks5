FROM --platform=linux/amd64 alpine:latest

RUN apk add --no-cache openvpn dante-server iptables bash curl python3 py3-pip

# Surfshark OpenVPN configs
RUN mkdir -p /etc/openvpn/surfshark
WORKDIR /etc/openvpn/surfshark

# Copy Surfshark OpenVPN config
COPY surfshark.ovpn surfshark.ovpn

# Place credentials
COPY credentials.txt /etc/openvpn/surfshark/credentials.txt

# SOCKS5 config (Dante)
RUN mkdir -p /etc/sockd
RUN printf "logoutput: stdout\ninternal: 0.0.0.0 port = 1080\nexternal: tun0\nsocksmethod: none\nclientmethod: none\nuser.privileged: root\nuser.unprivileged: nobody\n\nclient pass {\n    from: 0.0.0.0/0 to: 0.0.0.0/0\n    log: error\n}\n\nsocks pass {\n    from: 0.0.0.0/0 to: 0.0.0.0/0\n    log: error\n}\n" > /etc/sockd/sockd.conf

# Install Python packages for web server
RUN pip3 install requests[socks] pysocks --break-system-packages

# Web server
COPY webserver.py /webserver.py
RUN chmod +x /webserver.py

# Entrypoint script
COPY start.sh /start.sh
RUN chmod +x /start.sh

CMD ["/start.sh"]
