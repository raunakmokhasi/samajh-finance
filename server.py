"""Samajh Finance hosted classroom demo. Run python server.py."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json, os, time, threading
from urllib.parse import urlsplit
import engine
ROOT=Path(__file__).resolve().parent
os.environ.setdefault('SAMAJH_MODEL','gpt-5.4-mini')
# In-memory classroom demo quotas; reset when the service restarts.
LOCK=threading.Lock(); REQUESTS=[]; ACTIVE=threading.BoundedSemaphore(4)
MAX_HOURLY=int(os.environ.get('SAMAJH_HOURLY_LIMIT','120'))
MAX_DAILY=int(os.environ.get('SAMAJH_DAILY_LIMIT','300'))
def reserve():
    now=time.monotonic()
    with LOCK:
        REQUESTS[:]=[t for t in REQUESTS if now-t<86400]
        if len(REQUESTS)>=MAX_DAILY or sum(now-t<3600 for t in REQUESTS)>=MAX_HOURLY:return False
        REQUESTS.append(now);return True
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass # Do not log banking text or provider errors.
    def send(self,status,body,typ='application/json; charset=utf-8'):
        self.send_response(status);self.send_header('Content-Type',typ)
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Length',str(len(body)))
        self.end_headers();self.wfile.write(body)
    def js(self,status,obj): self.send(status,json.dumps(obj,ensure_ascii=False).encode())
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/':self.send(200,(ROOT/'index.html').read_bytes(),'text/html; charset=utf-8')
        elif path=='/health':self.js(200,{'ok':True})
        elif path=='/status':self.js(200,{'configured':bool(os.getenv('OPENAI_API_KEY') and os.getenv('SAMAJH_MODEL'))})
        else:self.js(404,{'error':'Not found'})
    def do_POST(self):
        if self.path!='/analyse':return self.js(404,{'error':'Not found'})
        # Accept only same-origin browser requests; this is not authentication.
        origin=self.headers.get('Origin',''); public=os.getenv('RENDER_EXTERNAL_URL','').rstrip('/')
        permitted={public} if public else {'http://127.0.0.1:'+str(self.server.server_port),'http://localhost:'+str(self.server.server_port)}
        if not origin or origin not in permitted:return self.js(403,{'error':'Open the application directly and try again.'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=12000:raise ValueError()
            d=json.loads(self.rfile.read(n));text=d.get('message');language=d.get('language')
            if not isinstance(text,str) or not 0<len(text.strip())<=1500 or len(text)>1500 or language not in engine.LANGUAGES or d.get('consent') is not True:raise ValueError()
        except (ValueError,TypeError,AttributeError):return self.js(400,{'error':'Enter a fictional message, select a language and confirm consent.'})
        if not os.getenv('OPENAI_API_KEY'):return self.js(503,{'error':'Live AI is not configured.'})
        if not ACTIVE.acquire(blocking=False):return self.js(429,{'error':'The service is busy. Please retry shortly.'})
        try:
            if not reserve():return self.js(429,{'error':'The classroom demo has reached its request limit.'})
            try: result=engine.live(text,language)
            except Exception as exc:
                print('Provider request failed:',type(exc).__name__,flush=True)
                return self.js(502,{'error':'Live AI could not return a valid response. Please retry.'})
            # Only output the validated explanation and model name; no raw provider response.
            self.js(200,result)
        finally:ACTIVE.release()
if __name__=='__main__':
    port=int(os.getenv('PORT','8765'));print(f'Samajh Finance listening on {port}',flush=True)
    ThreadingHTTPServer(('0.0.0.0',port),Handler).serve_forever()
