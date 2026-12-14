from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import sys

class SimpleHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        print(f"Received {self.command} request for path: {self.path} from {self.client_address[0]}")
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type","application/json")
            self.end_headers()
            
            backend_info = {"backend": self.server.backend_name, "status": "ONLINE"}
            json_response = json.dumps(backend_info).encode('utf-8')
            self.wfile.write(json_response)
        elif self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type","application/json")
            self.end_headers()
                        
            backend_info = {"backend": self.server.backend_name, "health-status": "HEALTHY"}
            json_response = json.dumps(backend_info).encode('utf-8')
            self.wfile.write(json_response)

        else:
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            
            error_info = {"error": "Not Found", "path": self.path}
            json_response = json.dumps(error_info).encode('utf-8')
            self.wfile.write(json_response)

if __name__ == "__main__":

    if len(sys.argv) < 3:
        print("Usage: python server.py <port> <backend_name>")
        sys.exit(1)

    port = int(sys.argv[1])         
    backend = sys.argv[2]          

    server_address = ('127.0.0.1', port) 
    httpd = HTTPServer(server_address, SimpleHandler)
    
    httpd.backend_name = backend

    print(f"Server '{backend}' started on port {port}")
    try:
        httpd.serve_forever(poll_interval=0.1)
    except KeyboardInterrupt:
        print("\nShutting down server")
    finally:
        httpd.server_close()
