import io, os, socket, threading, secrets, time, tkinter as tk
from tkinter import messagebox
from flask import Flask, Response, request, abort
from mss import mss
from PIL import Image

APP_NAME = 'PC Screen Connect'
PORT = int(os.environ.get('PSC_PORT', '8765'))
PIN = f'{secrets.randbelow(1000000):06d}'
app = Flask(__name__)

PAGE = r'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PC Screen Connect</title>
<style>*{box-sizing:border-box}html,body{font-family:system-ui;background:#05080f;color:#eef2ff;margin:0;width:100%;min-height:100%;text-align:center}main{max-width:1000px;margin:auto;padding:16px}input,button{font-size:17px;padding:12px;border-radius:9px;border:0;margin:6px}input{width:150px}button{background:#4f7cff;color:white}img{display:block;width:100%;height:calc(100dvh - 120px);object-fit:contain;background:#000;margin:12px auto 0;border-radius:8px}.muted{color:#aab6cf}body.live{padding:0}body.live main{max-width:none;padding:6px}body.live h2,body.live .muted,body.live #pin,body.live #connect,body.live #status{display:none}body.live img{height:100dvh;width:100vw;margin:0;border-radius:0;object-fit:contain}body.app-live main{padding:0;margin:0;max-width:none}body.app-live h2,body.app-live .muted,body.app-live #pin,body.app-live #connect,body.app-live button,body.app-live #status{display:none!important}body.app-live #screen{display:block;height:100dvh;width:100vw;margin:0;border-radius:0;object-fit:contain}</style></head><body><main><h2>PC Screen Connect</h2><p class="muted">Nhập mã PIN hiển thị trên máy tính để xem màn hình.</p><input id="pin" inputmode="numeric" maxlength="6" placeholder="Mã PIN"><button id="connect" onclick="watch()">Kết nối</button><button onclick="toggleView()">Toàn màn hình</button><p id="status" class="muted"></p><img id="screen" alt="Màn hình máy tính sẽ hiển thị ở đây" hidden></main>
<script>function toggleView(){document.body.classList.toggle('live');if(document.fullscreenElement){document.exitFullscreen?.()}else{document.documentElement.requestFullscreen?.().catch(()=>{});}}function watch(){let p=document.getElementById('pin').value.trim();if(!/^\d{6}$/.test(p)){document.getElementById('status').textContent='Mã PIN gồm 6 chữ số.';return;}let im=document.getElementById('screen');im.src='/stream?pin='+encodeURIComponent(p)+'&t='+Date.now();im.hidden=false;document.getElementById('status').textContent='Đang kết nối…';im.onload=()=>document.getElementById('status').textContent='Đang xem màn hình trực tiếp';im.onerror=()=>document.getElementById('status').textContent='Không kết nối được. Kiểm tra PIN và mạng.';}let params=new URLSearchParams(location.search);let initial=params.get('pin');if(initial){document.getElementById('pin').value=initial;if(params.get('appview')==='1'){document.body.classList.add('app-live');}watch();}</script></body></html>'''

@app.get('/')
def home(): return PAGE

@app.get('/health')
def health(): return {'app':'PC Screen Connect','status':'online'}

@app.get('/stream')
def stream():
    supplied = request.args.get('pin', '')
    import hmac
    if not hmac.compare_digest(supplied, PIN): abort(403)
    def frames():
        with mss() as sct:
            # monitors[0] is the complete virtual desktop (all connected monitors).
            monitor = sct.monitors[0]
            while True:
                shot = sct.grab(monitor)
                img = Image.frombytes('RGB', shot.size, shot.rgb)
                img.thumbnail((1920, 1200))
                buf = io.BytesIO(); img.save(buf, format='JPEG', quality=68, optimize=True)
                frame = buf.getvalue()
                yield (b'--frame\r\nContent-Type: image/jpeg\r\nContent-Length: ' + str(len(frame)).encode() + b'\r\n\r\n' + frame + b'\r\n')
                time.sleep(0.08)
    return Response(frames(), mimetype='multipart/x-mixed-replace; boundary=frame', headers={'Cache-Control':'no-store, no-cache, must-revalidate'})

def local_ips():
    ips=[]
    try:
        s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.connect(('8.8.8.8',80)); ips.append(s.getsockname()[0]); s.close()
    except Exception: pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(),None,socket.AF_INET):
            ip=info[4][0]
            if not ip.startswith('127.') and ip not in ips: ips.append(ip)
    except Exception: pass
    return ips or ['127.0.0.1']

class HostUI:
    def __init__(self, root):
        self.root=root; root.title(APP_NAME); root.geometry('560x430'); root.resizable(True,True)
        tk.Label(root,text=APP_NAME,font=('Segoe UI',20,'bold')).pack(pady=(18,4))
        tk.Label(root,text='Chia sẻ toàn bộ màn hình Windows (tất cả màn hình) • Chỉ xem',font=('Segoe UI',10)).pack()
        tk.Label(root,text='MÃ PIN',font=('Segoe UI',10,'bold')).pack(pady=(18,2))
        tk.Label(root,text=PIN,font=('Consolas',30,'bold'),fg='#1769d2').pack()
        tk.Label(root,text='Địa chỉ kết nối trong cùng Wi-Fi:',font=('Segoe UI',10,'bold')).pack(pady=(14,3))
        self.address=tk.Text(root,height=2,width=54,font=('Consolas',10)); self.address.pack()
        self.refresh_addresses()
        tk.Label(root,text=f'Cổng: {PORT}  |  Trạng thái: Đang chờ kết nối',fg='green').pack(pady=8)
        tk.Label(root,text='Điện thoại mở ứng dụng APK, nhập IP máy tính và mã PIN.',wraplength=470).pack(pady=4)
        tk.Label(root,text='Internet: dùng Tailscale trên cả hai thiết bị, sau đó nhập IP Tailscale của PC.',fg='#555',wraplength=470).pack(pady=4)
        tk.Button(root,text='Làm mới địa chỉ IP',command=self.refresh_addresses).pack(pady=7)
        tk.Button(root,text='Thoát và dừng chia sẻ',command=root.destroy).pack(pady=5)
    def refresh_addresses(self):
        self.address.delete('1.0','end')
        self.address.insert('1.0','\n'.join(f'http://{ip}:{PORT}' for ip in local_ips()))

def run_server(): app.run(host='0.0.0.0',port=PORT,threaded=True,use_reloader=False)

if __name__=='__main__':
    threading.Thread(target=run_server,daemon=True).start()
    root=tk.Tk(); HostUI(root); root.mainloop()
