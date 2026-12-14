from http.server import BaseHTTPRequestHandler, HTTPServer
import sys
import urllib.error
import urllib.request


class ProxyHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        # 3. Access the configured backend address from the server instance
        backend_url = f"{self.server.backend_pool[0]}{self.path}"
        print(f"Proxying request to: {backend_url}")
        req = urllib.request.Request(backend_url, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=3) as response:
                backend_status = response.status
                backend_body = response.read()

                # Get content-type from .headers and actively send it back
                content_type = response.headers.get(
                    "Content-Type", "application/json"
                )
                self.send_response(backend_status)
                self.send_header("Content-Type", content_type)
                self.end_headers()

                self.wfile.write(backend_body)
        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(e.read())
        except urllib.error.URLError:
            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                b'{"error": "Bad Gateway", "message": "Backend server is'
                b' unavailable"}'
            )


if __name__ == "__main__":
    # 1. Accept backend host and port through command-line arguments
    if len(sys.argv) < 3:
        print("Usage: python proxy.py <backend_host> <backend_port>")
        sys.exit(1)

    raw_backends = sys.argv[1:]
    backend_pool = []

    for item in raw_backends:
        parts = item.split(":")

        # 1. Check that there is a host AND a port, and host isn't empty
        if len(parts) != 2 or parts[0] == "":
            print(f"Invalid backend address: {item}")
            sys.exit(1)

        host = parts[0]
        try:
            port = int(parts[1])
            if port < 1 or port > 65535:
                raise ValueError
        except ValueError:
            print(f"Invalid port in address: {item}")
            sys.exit(1)

        # 2. Add the valid backend URL to your list
        backend_pool.append(f"http://{host}:{port}")

    # 2. Continue listening on port 8500
    server_address = ("127.0.0.1", 8500)
    proxy_server = HTTPServer(server_address, ProxyHandler)

    # Store the configured backend address on the server instance
    proxy_server.backend_pool = backend_pool

    print(f"Proxy server started on http://127.0.0.1:8500 -> Backend pool: {proxy_server.backend_pool}")
    try:
        proxy_server.serve_forever(poll_interval=0.1)
    except KeyboardInterrupt:
        print("\nShutting down proxy server")
    finally:
        proxy_server.server_close()
