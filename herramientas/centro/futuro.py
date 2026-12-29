import json,base64
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page();g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:print(m.text));g.goto('http://127.0.0.1:8123/t/fut/i.html');g.wait_for_function('window.png',timeout=60000)
    print(g.evaluate('feat')); json.dump(g.evaluate('bloques'),open('/home/claude/w/bloques.json','w')); json.dump(g.evaluate('sal'),open('/home/claude/w/futuro.json','w')); open('/home/claude/w/futuro.webp','wb').write(base64.b64decode(g.evaluate('png').split(',')[1])); b.close()
