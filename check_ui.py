import os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-sandbox'])
    for w in (375,1280):
        t=b.new_page(viewport=dict(width=w,height=840))
        t.goto(Path('index.html').resolve().as_uri())
        assert t.locator('option').count()==365 and t.locator('polyline').count()==4
        t.select_option('select','2025-02-13')
        assert '10529 · HE 16' in t.inner_text('#legend')
        assert t.evaluate('document.body.scrollWidth<=innerWidth')
        print(w,'OK')
    b.close()
