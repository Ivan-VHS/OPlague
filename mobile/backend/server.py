#!/usr/bin/env python3
"""OPlague Mobile Evidence Core mobile-local backend. Python 3.10+, stdlib only; no network dependency."""
from __future__ import annotations
import json, os, platform, secrets, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PRODUCT = "OPlague Mobile Evidence Core"
VERSION = "0.1.0"
ROOT = Path(os.environ.get("IVAN_VHS_MOBILE_WORKSPACE", str(Path.home() / "IvanVHS"))).resolve()
MAX_BODY = 65536
import hashlib
def execute(req):
    if req["operation"]!="evidence.sha256": raise ValueError("unsupported operation")
    name=req.get("relative_path")
    if not isinstance(name,str) or not name or "\\0" in name: raise ValueError("relative_path required")
    p=(ROOT/name).resolve()
    if not p.is_relative_to(ROOT) or not p.is_file(): raise ValueError("path must resolve to a file inside configured workspace")
    if p.stat().st_size>64*1024*1024: raise ValueError("file exceeds 64 MiB evidence limit")
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return {"path":str(p.relative_to(ROOT)),"size":p.stat().st_size,"sha256":h.hexdigest(),"operation":"read-only","execution":"none"}

class Handler(BaseHTTPRequestHandler):
    server_version = PRODUCT.replace(" ", "-") + "/" + VERSION
    def reply(self, code, data):
        raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw))); self.send_header("Cache-Control", "no-store")
        self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        if self.path == "/health":
            return self.reply(200, {"ok": True, "product": PRODUCT, "version": VERSION})
        if self.path == "/v1/capabilities":
            return self.reply(200, {"product": PRODUCT, "version": VERSION, "operations": ["evidence.sha256"], "workspace": str(ROOT)})
        return self.reply(404, {"error": "not_found"})
    def do_POST(self):
        if self.path != "/v1/execute": return self.reply(404, {"error":"not_found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 2 or length > MAX_BODY: return self.reply(413, {"error":"body_size_invalid"})
            req = json.loads(self.rfile.read(length))
            if not isinstance(req, dict) or not isinstance(req.get("operation"), str):
                return self.reply(400, {"error":"expected_json_object_with_operation"})
            result = execute(req)
            return self.reply(200, {"ok":True,"request_id":secrets.token_hex(8),"result":result})
        except (ValueError, TypeError, KeyError) as e:
            return self.reply(400, {"error":"invalid_request","detail":str(e)[:240]})
        except Exception:
            return self.reply(500, {"error":"backend_failure"})
    def log_message(self, fmt, *args): pass

def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    host = os.environ.get("IVAN_VHS_BIND", "127.0.0.1")
    port = int(os.environ.get("IVAN_VHS_PORT", "8765"))
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit("Refusing non-loopback bind; configure a reviewed authenticated gateway.")
    server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    print(f"{PRODUCT} mobile backend listening at http://{host}:{port}")
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__ == "__main__": main()
