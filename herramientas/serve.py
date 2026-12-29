import http.server,sys,os
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        p=p.split('?')[0]
        if p.startswith('/three/'): return '/home/claude/t/node_modules/three/'+p[7:]
        if p.startswith('/t/'): return '/home/claude/t/chk/'+p[3:]
        return '/home/claude/mvd'+p
    def log_message(s,*a): pass
    def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()
H.extensions_map['.js']='text/javascript'
http.server.ThreadingHTTPServer(('127.0.0.1',8123),H).serve_forever()
