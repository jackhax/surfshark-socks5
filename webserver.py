#!/usr/bin/env python3
import http.server
import socketserver
import json
import subprocess
import socket
import requests
import time
import threading
from datetime import datetime

class StatusHandler(http.server.SimpleHTTPRequestHandler):
    
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            
            # Get system info
            status_info = self.get_status_info()
            
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Surfshark SOCKS5 Proxy Status</title>
                <meta http-equiv="refresh" content="30">
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
                    .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                    h1 {{ color: #2c5aa0; text-align: center; }}
                    .status-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin: 20px 0; }}
                    .status-card {{ background: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 4px solid #28a745; }}
                    .status-card.warning {{ border-left-color: #ffc107; }}
                    .status-card.error {{ border-left-color: #dc3545; }}
                    .label {{ font-weight: bold; color: #495057; }}
                    .value {{ color: #007bff; font-family: monospace; }}
                    .footer {{ text-align: center; margin-top: 30px; color: #6c757d; font-size: 12px; }}
                    .refresh {{ background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }}
                    .refresh:hover {{ background: #0056b3; }}
                    .refresh:disabled {{ background: #6c757d; cursor: not-allowed; }}
                    #speedtest-results {{ animation: fadeIn 0.5s; }}
                    @keyframes fadeIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
                    .speed-result {{ background: #d4edda; border-left-color: #28a745; }}
                    .loading {{ color: #6c757d; font-style: italic; }}
                </style>
                <script>
                    async function runSpeedTest() {{
                        const btn = document.getElementById('speedtest-btn');
                        const results = document.getElementById('speedtest-results');
                        const grid = document.getElementById('speed-grid');
                        
                        btn.disabled = true;
                        btn.innerHTML = '⏳ Running Speed Test...';
                        results.style.display = 'block';
                        grid.innerHTML = '<div class="status-card loading">Running speed test, please wait...</div>';
                        
                        try {{
                            const response = await fetch('/api/speedtest');
                            const data = await response.json();
                            
                            if (data.error) {{
                                grid.innerHTML = `<div class="status-card error"><div class="label">Error:</div><div class="value">${{data.error}}</div></div>`;
                            }} else {{
                                grid.innerHTML = `
                                    <div class="status-card speed-result">
                                        <div class="label">Download Speed:</div>
                                        <div class="value">${{data.download_speed}} KB/sec</div>
                                    </div>
                                    <div class="status-card speed-result">
                                        <div class="label">Latency:</div>
                                        <div class="value">${{data.latency}}ms</div>
                                    </div>
                                    <div class="status-card speed-result">
                                        <div class="label">File Size:</div>
                                        <div class="value">${{data.file_size}} KB</div>
                                    </div>
                                    <div class="status-card speed-result">
                                        <div class="label">Test Duration:</div>
                                        <div class="value">${{data.duration}}s</div>
                                    </div>
                                    <div class="status-card speed-result">
                                        <div class="label">External IP:</div>
                                        <div class="value">${{data.external_ip}}</div>
                                    </div>
                                    <div class="status-card speed-result">
                                        <div class="label">Test Time:</div>
                                        <div class="value">${{data.timestamp}}</div>
                                    </div>
                                `;
                            }}
                        }} catch (error) {{
                            grid.innerHTML = `<div class="status-card error"><div class="label">Error:</div><div class="value">Failed to run speed test</div></div>`;
                        }}
                        
                        btn.disabled = false;
                        btn.innerHTML = '🚀 Run Speed Test';
                    }}
                </script>
            </head>
            <body>
                <div class="container">
                    <h1>🔒 Surfshark SOCKS5 Proxy Status</h1>
                    
                    <div class="status-grid">
                        <div class="status-card">
                            <div class="label">SOCKS5 Proxy Status:</div>
                            <div class="value">{status_info['socks5_status']}</div>
                        </div>
                        <div class="status-card">
                            <div class="label">Proxy Address:</div>
                            <div class="value">{status_info['proxy_address']}</div>
                        </div>
                        <div class="status-card">
                            <div class="label">VPN Status:</div>
                            <div class="value">{status_info['vpn_status']}</div>
                        </div>
                        <div class="status-card">
                            <div class="label">VPN Interface IP:</div>
                            <div class="value">{status_info['vpn_ip']}</div>
                        </div>
                        <div class="status-card">
                            <div class="label">External IP:</div>
                            <div class="value">{status_info['external_ip']}</div>
                        </div>
                        <div class="status-card">
                            <div class="label">Container IP:</div>
                            <div class="value">{status_info['container_ip']}</div>
                        </div>
                    </div>
                    
                    <div style="background: #e9ecef; padding: 20px; border-radius: 8px; margin: 20px 0;">
                        <h3>🔧 Connection Details</h3>
                        <p><strong>SOCKS5 Proxy:</strong> Use <code>127.0.0.1:1080</code> in your applications</p>
                        <p><strong>Protocol:</strong> SOCKS5 (no authentication required)</p>
                        <p><strong>VPN Provider:</strong> Surfshark</p>
                        <p><strong>Test Command:</strong> <code>curl --socks5 127.0.0.1:1080 https://httpbin.org/ip</code></p>
                    </div>
                    
                    <div style="background: #fff3cd; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #ffc107;">
                        <h3>⚡ Speed Test</h3>
                        <div id="speedtest-section">
                            <button id="speedtest-btn" class="refresh" onclick="runSpeedTest()">🚀 Run Speed Test</button>
                            <div id="speedtest-results" style="margin-top: 15px; display: none;">
                                <div class="status-grid" id="speed-grid"></div>
                            </div>
                        </div>
                    </div>
                    
                    <div style="text-align: center;">
                        <button class="refresh" onclick="location.reload()">🔄 Refresh Status</button>
                    </div>
                    
                    <div class="footer">
                        Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}<br>
                        Auto-refresh every 30 seconds
                    </div>
                </div>
            </body>
            </html>
            """
            self.wfile.write(html.encode('utf-8'))
            
        elif self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            
            status_info = self.get_status_info()
            self.wfile.write(json.dumps(status_info, indent=2, ensure_ascii=False).encode('utf-8'))
            
        elif self.path == '/api/speedtest':
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            
            # Prevent multiple simultaneous speed tests
            if speed_test_state["running"]:
                result = {"error": "Speed test already running, please wait..."}
            else:
                result = self.run_speed_test()
            
            self.wfile.write(json.dumps(result, indent=2, ensure_ascii=False).encode('utf-8'))
        else:
            self.send_error(404)
    
    def get_status_info(self):
        status = {}
        
        # Check SOCKS5 proxy status
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('127.0.0.1', 1080))
            sock.close()
            status['socks5_status'] = '✅ Running' if result == 0 else '❌ Not Running'
            status['proxy_address'] = '127.0.0.1:1080'
        except:
            status['socks5_status'] = '❌ Error'
            status['proxy_address'] = '127.0.0.1:1080 (unreachable)'
        
        # Check VPN interface
        try:
            result = subprocess.run(['ip', 'addr', 'show', 'tun0'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                status['vpn_status'] = '✅ Connected'
                # Extract IP from output
                lines = result.stdout.split('\n')
                vpn_ip = 'Not found'
                for line in lines:
                    if 'inet ' in line and 'scope global' in line:
                        vpn_ip = line.strip().split()[1]
                        break
                status['vpn_ip'] = vpn_ip
            else:
                status['vpn_status'] = '❌ Disconnected'
                status['vpn_ip'] = 'N/A'
        except:
            status['vpn_status'] = '❌ Error'
            status['vpn_ip'] = 'N/A'
        
        # Get external IP through proxy
        try:
            response = requests.get('https://httpbin.org/ip', 
                                  proxies={'http': 'socks5://127.0.0.1:1080',
                                          'https': 'socks5://127.0.0.1:1080'}, 
                                  timeout=10)
            if response.status_code == 200:
                external_data = response.json()
                status['external_ip'] = f"🌍 {external_data.get('origin', 'Unknown')}"
            else:
                status['external_ip'] = '❌ Failed to get IP'
        except:
            status['external_ip'] = '❌ Proxy not working'
        
        # Get container IP
        try:
            result = subprocess.run(['hostname', '-i'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                status['container_ip'] = result.stdout.strip()
            else:
                status['container_ip'] = 'Unknown'
        except:
            status['container_ip'] = 'Unknown'
        
        return status
    
    def run_speed_test(self):
        """Run a speed test through the SOCKS5 proxy"""
        speed_test_state["running"] = True
        
        try:
            # Test parameters
            test_url = 'https://httpbin.org/bytes/51200'  # 50KB test file
            file_size_bytes = 51200
            file_size_kb = file_size_bytes / 1024
            
            # Measure latency first
            latency_start = time.time()
            try:
                latency_response = requests.get('https://httpbin.org/get', 
                                              proxies={'http': 'socks5://127.0.0.1:1080',
                                                      'https': 'socks5://127.0.0.1:1080'}, 
                                              timeout=10)
                latency_ms = round((time.time() - latency_start) * 1000, 1)
            except:
                latency_ms = "Failed"
            
            # Get external IP
            try:
                ip_response = requests.get('https://httpbin.org/ip', 
                                         proxies={'http': 'socks5://127.0.0.1:1080',
                                                 'https': 'socks5://127.0.0.1:1080'}, 
                                         timeout=10)
                external_ip = ip_response.json().get('origin', 'Unknown') if ip_response.status_code == 200 else 'Unknown'
            except:
                external_ip = 'Failed'
            
            # Download speed test
            start_time = time.time()
            response = requests.get(test_url, 
                                  proxies={'http': 'socks5://127.0.0.1:1080',
                                          'https': 'socks5://127.0.0.1:1080'}, 
                                  timeout=30)
            end_time = time.time()
            
            if response.status_code == 200:
                duration = round(end_time - start_time, 2)
                bytes_downloaded = len(response.content)
                speed_bps = bytes_downloaded / duration
                speed_kbps = round(speed_bps / 1024, 2)
                
                result = {
                    "download_speed": speed_kbps,
                    "latency": latency_ms,
                    "file_size": round(file_size_kb, 1),
                    "duration": duration,
                    "external_ip": external_ip,
                    "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    "bytes_downloaded": bytes_downloaded,
                    "status": "success"
                }
                
                speed_test_state["last_result"] = result
            else:
                result = {"error": f"HTTP Error: {response.status_code}"}
                
        except requests.exceptions.RequestException as e:
            result = {"error": f"Connection error: {str(e)}"}
        except Exception as e:
            result = {"error": f"Test failed: {str(e)}"}
        
        finally:
            speed_test_state["running"] = False
        
        return result

# Global variable to share speed test state across requests
speed_test_state = {"running": False, "last_result": None}

if __name__ == '__main__':
    PORT = 8080
    with socketserver.TCPServer(("", PORT), StatusHandler) as httpd:
        print(f"Web server running on port {PORT}")
        httpd.serve_forever()
