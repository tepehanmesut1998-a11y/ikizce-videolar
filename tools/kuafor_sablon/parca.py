import sys;SF=sys.argv[1];sys.argv=sys.argv[1:]
if sys.argv[1]!='-k':A,Z,OUT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];sys.argv=sys.argv[:1]
else:sys.argv=sys.argv[1:]
import sys,http.server,threading,functools,subprocess,os,base64
from playwright.sync_api import sync_playwright as s
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory='site'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with s() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page(viewport={'width':1080,'height':1920});g.on('pageerror',lambda e:print('HATA',e))
    g.goto(f'http://127.0.0.1:{sv.server_port}/{SF}',wait_until='load');D=g.evaluate('init()')
    c=g.context.new_cdp_session(g)
    def shot():return base64.b64decode(c.send('Page.captureScreenshot',{'format':'jpeg','quality':92})['data'])
    if len(sys.argv)>1:
        for x in sys.argv[1:]:g.evaluate(f'R({x})');open(f'k{x}.jpg','wb').write(shot())
    else:
        f=subprocess.Popen(('ffmpeg -y -v error -f image2pipe -framerate 30 -c:v mjpeg -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p t_'+OUT).split(),stdin=subprocess.PIPE)
        for n in range(A,Z):g.evaluate(f'R({n/30})');f.stdin.write(shot())
        f.stdin.close();assert f.wait()==0;os.rename('t_'+OUT,OUT);print(D)
    b.close()
