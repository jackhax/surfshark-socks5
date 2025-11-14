# Surfshark SOCKS5 Proxy Docker Container

A Docker container that provides a SOCKS5 proxy through Surfshark VPN with a built-in web dashboard for monitoring connection status.

## Features

- 🔒 **Secure VPN Connection**: Uses Surfshark OpenVPN for encrypted traffic
- 🌐 **SOCKS5 Proxy**: Local proxy server on port 1080
- 📊 **Web Dashboard**: Real-time status monitoring on port 8081
- 🔄 **Auto-refresh**: Dashboard updates every 30 seconds
- 📱 **Responsive UI**: Works on desktop and mobile devices
- 🛠️ **JSON API**: Programmatic access to status data

## Quick Start

1. **Clone or download** this repository
2. **Set up your Surfshark configuration**:
   ```bash
   # Copy the example files
   cp credentials.txt.example credentials.txt
   cp surfshark.ovpn.example surfshark.ovpn
   ```
3. **Add your credentials** to `credentials.txt`:
   ```
   your_surfshark_username
   your_surfshark_password
   ```
4. **Configure your VPN server** in `surfshark.ovpn` (see Configuration section below)
5. **Build and run** the container:
   ```bash
   docker compose up -d
   ```
6. **Access the web dashboard** at: http://localhost:8081
7. **Use the SOCKS5 proxy** at: `127.0.0.1:1080`

## File Structure

```
surfshark-socks5/
├── Dockerfile                  # Container build instructions
├── docker-compose.yml          # Docker Compose configuration
├── start.sh                   # Container startup script
├── webserver.py               # Web dashboard and API server
├── surfshark.ovpn.example     # Example Surfshark OpenVPN configuration
├── credentials.txt.example    # Example credentials file
├── .gitignore                 # Git ignore file (excludes sensitive files)
└── README.md                 # This file
```

## Configuration

### Initial Setup

Before running the container, you need to set up your Surfshark configuration:

1. **Copy the example files**:
   ```bash
   cp credentials.txt.example credentials.txt
   cp surfshark.ovpn.example surfshark.ovpn
   ```

2. **Edit `credentials.txt`** with your Surfshark account details:
   ```
   your_username
   your_password
   ```

3. **Configure `surfshark.ovpn`** with your preferred server:
   - Download your OpenVPN configuration from [Surfshark's setup page](https://my.surfshark.com/vpn/manual-setup/main/openvpn)
   - Replace the example file with your downloaded configuration, or
   - Edit the `remote` line in the example file to use your preferred server

### Surfshark Server Configuration

To use a different Surfshark server, edit the `remote` line in `surfshark.ovpn`:

```bash
# Examples of different servers:
remote us-nyc.prod.surfshark.com 1443    # New York, USA
remote uk-lon.prod.surfshark.com 1443    # London, UK  
remote nl-ams.prod.surfshark.com 1443    # Amsterdam, Netherlands
remote jp-tok.prod.surfshark.com 1443    # Tokyo, Japan
```

**Find your server**: Visit [Surfshark's server list](https://surfshark.com/servers) to find the server hostname for your preferred location.

### Getting Your Surfshark Configuration

For the most up-to-date configuration:

1. **Log in to your Surfshark account** at [my.surfshark.com](https://my.surfshark.com)
2. **Go to VPN → Manual Setup → OpenVPN**
3. **Choose your preferred location** and download the `.ovpn` file
4. **Replace `surfshark.ovpn`** with your downloaded file
5. **Ensure the credentials path** in the config points to `/etc/openvpn/surfshark/credentials.txt`

The example configuration uses New York servers and should work out of the box, but downloading fresh configs ensures you have the latest certificates and optimal server selection.

### Ports

- **SOCKS5 Proxy**: `127.0.0.1:1080`
- **Web Dashboard**: `http://localhost:8081`

## Usage Examples

### Testing the SOCKS5 Proxy

```bash
# Test with curl
curl --socks5 127.0.0.1:1080 https://httpbin.org/ip

# Test with wget
wget --proxy-user="" --proxy-password="" \
     --proxy=on --socks-proxy=127.0.0.1:1080 \
     -O - https://httpbin.org/ip
```

### Using with Applications

Configure your applications to use:
- **Proxy Type**: SOCKS5
- **Host**: `127.0.0.1`
- **Port**: `1080`
- **Authentication**: None required

### Browser Configuration

**Firefox**:
1. Settings → Network Settings → Manual proxy configuration
2. SOCKS Host: `127.0.0.1` Port: `1080`
3. Select "SOCKS v5"

**Chrome** (via command line):
```bash
chrome --proxy-server="socks5://127.0.0.1:1080"
```

## Web Dashboard

The web dashboard provides:

- **Connection Status**: VPN and SOCKS5 proxy status
- **IP Information**: Current external IP and VPN interface details
- **Usage Instructions**: Ready-to-copy configuration details
- **Auto-refresh**: Updates every 30 seconds
- **Mobile Support**: Responsive design for all devices

### Dashboard Screenshots

The dashboard shows:
- ✅ SOCKS5 Proxy Status
- ✅ VPN Connection Status
- 🌐 External IP Address
- 📡 VPN Interface IP
- 🔧 Connection Instructions

## API Endpoints

### GET /
Returns the HTML dashboard

### GET /api/status
Returns JSON status information:
```json
{
  "socks5_status": "✅ Running",
  "proxy_address": "127.0.0.1:1080",
  "vpn_status": "✅ Connected", 
  "vpn_ip": "10.7.7.6/24",
  "external_ip": "146.70.186.166",
  "container_ip": "172.20.0.2"
}
```

## Docker Commands

### Build and Run
```bash
# Build and start in background
docker compose up -d

# View logs
docker compose logs -f

# Stop container
docker compose down

# Rebuild from scratch
docker compose build --no-cache
docker compose up -d
```

### Manual Docker Commands
```bash
# Build image
docker build -t surfshark-socks5 .

# Run container
docker run -d \
  --name surfshark-socks \
  --cap-add NET_ADMIN \
  --device /dev/net/tun \
  -p 1080:1080 \
  -p 8081:8080 \
  surfshark-socks5
```

## Troubleshooting

### Container Won't Start
1. Check if you have Docker Desktop running
2. Ensure `credentials.txt` contains valid Surfshark credentials
3. Check port availability: `netstat -ano | findstr :1080`

### SOCKS5 Proxy Not Working
1. Verify container is running: `docker ps`
2. Check container logs: `docker logs surfshark-socks`
3. Test connection: `curl --socks5 127.0.0.1:1080 https://httpbin.org/ip`

### Web Dashboard Not Accessible
1. Check if port 8081 is available
2. Try accessing: http://127.0.0.1:8081
3. Check firewall settings

### VPN Connection Issues
1. Verify Surfshark credentials are correct in `credentials.txt`
2. Check if your network blocks VPN connections
3. Try different Surfshark servers by updating the `remote` line in `surfshark.ovpn`
4. Ensure you have an active Surfshark subscription
5. Download a fresh OpenVPN config from Surfshark if the example doesn't work

## Security Notes

- 🔐 **Keep your `credentials.txt` file secure** and never commit it to version control
- 📁 **The `.gitignore` file excludes** `credentials.txt` and `*.ovpn` files from git
- 🛡️ The container runs with elevated privileges (`NET_ADMIN`) required for VPN functionality
- 🌐 All traffic through the SOCKS5 proxy is encrypted via Surfshark VPN
- 🔒 No authentication is required for the SOCKS5 proxy (localhost only)
- ⚠️ **Example files are safe to commit** - they contain no sensitive information

## Requirements

- Docker Desktop (Windows/Mac) or Docker Engine (Linux)
- Docker Compose
- Active Surfshark VPN subscription
- Available ports: 1080 (SOCKS5) and 8081 (Web Dashboard)

## Technical Details

- **Base Image**: Alpine Linux (minimal footprint)
- **VPN Client**: OpenVPN
- **SOCKS5 Server**: Dante
- **Web Server**: Python3 HTTP server
- **Network**: Bridge mode with port forwarding

## License

This project is for educational and personal use. Ensure you comply with Surfshark's Terms of Service.

## Support

For issues related to:
- **Surfshark**: Contact Surfshark support
- **Docker**: Check Docker documentation
- **This container**: Create an issue in this repository

---

**⚠️ Disclaimer**: This is an unofficial implementation. Use at your own risk and ensure compliance with your VPN provider's terms of service.
