from http.server import BaseHTTPRequestHandler, HTTPServer
import json, os
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body=json.dumps({"status":"ok","service":"kanthi-kiran-api"}).encode()
        self.send_response(200); self.send_header("Content-Type","application/json"); self.send_header("Access-Control-Allow-Origin","*"); self.end_headers(); self.wfile.write(body)
    def log_message(self,*args): pass
if __name__=="__main__":
    HTTPServer(("0.0.0.0",int(os.environ.get("PORT",8000))),H).serve_forever()
