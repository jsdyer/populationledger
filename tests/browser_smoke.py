"""Exercise selection, sharing and export in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def main():
    shots = ROOT/'browser-checks'
    shots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as inbox:
        shutil.copytree(ROOT/'dist', Path(inbox)/'populationledger')
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=inbox))
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch()
                for w in [1320,375,320]:
                    page=browser.new_page(viewport={'width':w,'height':980})
                    page.set_default_timeout(5500)
                    errors=[]
                    page.on("pageerror",lambda e: errors.append(str(e)))
                    page.on("console",lambda m: print(m.text) if m.type=="error" else None)
                    page.route("**/assets/*.js",lambda r:r.fulfill(status=200,body='',content_type="text/javascript"))
                    page.goto(f'http://127.0.0.1:{server.server_port}/populationledger/')
                    page.wait_for_selector('#app:not([hidden])')
                    page.screenshot(path=shots/f'first-{w}.png')
                    assert page.evaluate('document.documentElement.scrollWidth')<=w
                    assert page.input_value('#subject')=='Canada'
                    page.select_option('#end','2026-10-01')
                    page.select_option('#start','2026-07-01')
                    assert '+61,529' in page.inner_text('#popDelta')
                    assert '-67,183' in page.inner_text('#nprDelta')
                    page.click('#ranking button:has-text("Nova Scotia")')
                    page.select_option('#flow','2025-01-01')
                    page.click('#annual')
                    with page.expect_download() as item:page.click('#csv')
                    assert 'Nova Scotia' in item.value.path().read_text()
                    page.screenshot(path=shots/f'second-{w}.png',full_page=True)
                    page.click('a[href="#archive"]')
                    assert 'edition=' in page.url
                    page.reload()
                    page.wait_for_selector('#app:not([hidden])')
                    assert page.input_value('#subject')=='Nova Scotia'
                    assert page.evaluate('document.documentElement.scrollWidth')<=w
                    assert not errors,errors
                    page.close()
                browser.close()
        finally:
            server.shutdown()
            server.server_close()
    print('Desktop and mobile checks passed')
if __name__=='__main__':main()
