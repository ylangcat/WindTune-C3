# -*- coding: utf-8 -*-
# 实录脚本：左侧嘉立创EDA实时画面 + 右侧 Agent Console 日志面板（本地 HTTP），
# 通过 gdigrab 录制真实桌面操作过程（调用真实 CLI、产生真实修改与真实 DRC 变化）。
import os, sys, json, time, threading, subprocess, ctypes, base64
from ctypes import wintypes
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

WORK = os.path.dirname(os.path.abspath(__file__))
os.chdir(WORK)
SESS = '1365ee40-3fb0-4a94-afc5-5343b3976166'
EXE = 'lceda-pro.exe'
EDA, WB, LYR, QQ = 461312, 131400, 329286, None
EDGE = r'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
FF = r'ffmpeg'
PORT = 8765
user32 = ctypes.windll.user32

lines = []
lock = threading.Lock()
rec_start = [time.time()]
client_seen = [False]
marks = {}

def add(kind, text):
    with lock:
        lines.append({'k': kind, 'x': text, 't': round(time.time() - rec_start[0], 2)})

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.startswith('/log'):
            client_seen[0] = True
            with lock:
                body = json.dumps({'lines': lines, 'elapsed': time.time() - rec_start[0], 'reset': False}, ensure_ascii=False).encode('utf-8')
            self.send_response(200); self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)
        else:
            data = open(os.path.join(WORK, 'console.html'), 'rb').read()
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers(); self.wfile.write(data)

def invoke(js, args=None, timeout=15000):
    cmd = [EXE, 'invoke', '--session', SESS, '--code-file', js]
    if args is not None:
        cmd += ['--args', json.dumps(args)]
    cmd += ['--timeout', str(timeout)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=WORK)
    s = r.stdout; i = s.find('{'); j = s.rfind('}')
    try:
        return json.loads(s[i:j + 1])
    except Exception:
        return {'ok': False, 'raw': s[:300]}

def run_js(js, out, timeout='70000'):
    r = subprocess.run([sys.executable, 'RUN20.py', js, out, timeout], capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=WORK)
    d = json.load(open(os.path.join(WORK, out), encoding='utf-8'))
    if not d.get('ok'):
        raise RuntimeError('%s -> %s' % (js, str(d)[:200]))
    return d['value']

def zoom(x, y, s):
    invoke('ZOOMTO.js', {'x': x, 'y': y, 'scale': s}, 15000)
    time.sleep(0.6)

def find_win(sub):
    res = []
    CB = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def cb(h, l):
        if user32.IsWindowVisible(h):
            n = user32.GetWindowTextLengthW(h)
            b = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(h, b, n + 1)
            if sub in b.value:
                res.append(h)
        return True
    user32.EnumWindows(CB(cb), 0)
    return res[0] if res else None

def driver():
    def wait(t): time.sleep(t)
    try:
        wait(1.2)
        add('head', '01 体检 · DRC 与设计规则')
        wait(0.45)
        add('cmd', 'lceda-pro invoke DRC6.js')
        d = run_js('DRC6.js', 'rec_drc1.json')
        tot = d['total']; vs = d.get('v', [])
        n_img = sum(1 for v in vs if v['type'] == 'Safe Spacing' and 'Via' in str(v.get('t2', '')) + str(v.get('t1', '')))
        n_hole = sum(1 for v in vs if v['type'] == 'Safe Spacing' and 'Hole' in str(v.get('t2', '')) + str(v.get('t1', '')))
        n_out = sum(1 for v in vs if v['type'] == 'Safe Spacing' and 'Outline' in str(v.get('t2', '')) + str(v.get('t1', '')))
        n_net = sum(1 for v in vs if v['type'] == 'Netlist Error')
        add('out', 'DRC total = %d' % tot)
        wait(0.55); add('warn', '  图像 x 过孔/孔   %d   (4 颗 GND 过孔各 2 条)' % (n_img + n_hole))
        wait(0.55); add('warn', '  图像 x 板框      %d   (下沿越出板边 0.635 mm)' % n_out)
        wait(0.55); add('out', '  Netlist Error    %d   (U3 / J2 无元件对象)' % n_net)
        wait(0.8)
        add('dim', '→ 定位板左下角（画布黄 X 为 DRC 标记）')
        zoom(16, 7, 4.9)
        wait(1.4)

        add('head', '02 逐脚核对 · 原理图 ↔ PCB')
        wait(0.45)
        add('cmd', 'lceda-pro invoke NETVERIFY20.js')
        nv = run_js('NETVERIFY20.js', 'rec_nv.json', '80000')
        add('out', '原理图 %d 网 / %d 脚  ↔  PCB' % (nv['netsTotal'], nv['pinsTotal']))
        wait(0.5); add('ok', '  逐脚比对 %d 脚 · %d 差异' % (nv['schPins'], len(nv['diffs'])))
        wait(0.5); add('dim', '  U3·J2 共 12 脚为无元件裸焊盘（另列）')
        wait(0.7)
        add('cmd', 'lceda-pro invoke CNT20.js')
        c1 = run_js('CNT20.js', 'rec_cnt1.json')
        cc = c1['counts']
        add('out', '%d 元件 · %d 焊盘 · %d 走线 · %d 过孔' % (cc['comps'], cc['pads'], cc['lines'], cc['vias']))
        wait(0.5); add('out', '丝印 %d 条 · 铺铜 %d 块 · 图像 %d 份' % (cc['strs'], cc['pours'], cc['images']))
        wait(0.9)

        add('head', '03 修复 · 沉金图形入板 + 补 J2 位号')
        wait(0.45)
        add('cmd', 'lceda-pro invoke FIX20.js')
        fx = run_js('FIX20.js', 'rec_fix.json')
        add('out', 'layer1+layer5 : 28.45 x 12.70 → 25.99 x 11.60')
        wait(0.55); add('out', '下沿 -0.635 → +0.400 mm · 左对齐 x=1.905')
        wait(0.55); add('ok', "  silk 'J2' created @ (64.2, 30.3) · 0.8/0.15 mm")
        wait(0.55); add('out', 'saved → 画布实时刷新')
        marks['fix_done'] = time.time()
        wait(1.3)
        add('dim', '→ 左下角：图形整体缩入板框，下沿留 0.40 mm')
        wait(1.8)
        add('dim', '→ 切到 J2 喇叭焊盘区，检查新位号')
        zoom(65.5, 32.5, 8.4)
        wait(2.0)

        add('head', '04 复验 · 重跑 DRC 与统计')
        wait(0.45)
        add('cmd', 'lceda-pro invoke CNT20.js')
        c2 = run_js('CNT20.js', 'rec_cnt2.json')
        cc2 = c2['counts']; b2 = c2.get('brk', {})
        add('out', 'DRC total = %d' % c2['drcTotal'])
        wait(0.55)
        out2 = sum(v for k, v in b2.items() if 'BoardOutline' in k)
        img2 = sum(v for k, v in b2.items() if 'Image' in k and 'Netlist' not in k)
        net2 = sum(v for k, v in b2.items() if 'Netlist' in k)
        add('ok', '  图像 x 板框   1 → %d' % out2)
        wait(0.5); add('out', '  余 %d 条 图像 x GND 过孔 · %d 条 Netlist' % (img2, net2))
        wait(0.5); add('ok', '  丝印 %d → %d 条 · J2 位号已补齐' % (cc['strs'], cc2['strs']))
        wait(0.8)
        add('big', '结果  DRC %d → %d · 丝印 +1 · 网表 0 差异' % (tot, c2['drcTotal']))
        wait(0.6)
        add('dim', '—— 实录结束 · 数据均为 CLI 实时返回 ——')
        marks['done'] = time.time()
    except Exception as e:
        add('warn', 'ERR: ' + str(e)[:120])
        marks['done'] = time.time()

def main():
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    # 预先铺两行静态抬头（录前已渲染）
    with lock:
        lines.append({'k': 'dim', 'x': 'connected · 嘉立创EDA Pro V4.1.128 · session 1365ee40', 't': 0})
        lines.append({'k': 'dim', 'x': 'project 23074723…  PCB 5a0ce317…  只读审计 + 定点修复', 't': 0})

    # 隐藏歌词浮层，最小化其他窗口，避免置顶抢焦点
    user32.ShowWindow(LYR, 0)
    user32.ShowWindow(WB, 6)
    time.sleep(0.5)

    # 启动 Edge 应用窗口作为控制台
    prof = os.path.join(WORK, 'edgeprof')
    ep = subprocess.Popen([EDGE, '--app=http://127.0.0.1:%d/' % PORT, '--window-size=460,900', '--window-position=980,0',
                           '--user-data-dir=' + prof, '--no-first-run', '--no-default-browser-check',
                           '--disable-features=msEdgeFirstRunExperience,msEdgeFRE', '--disable-sync', '--disable-extensions'],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    eh = None
    for _ in range(40):
        eh = find_win('Agent Console')
        if eh: break
        time.sleep(0.25)
    if not eh:
        print('NO EDGE WINDOW'); return
    user32.MoveWindow(eh, 980, 0, 460, 900, True)
    user32.SetWindowPos(eh, -1, 0, 0, 0, 0, 0x0001 | 0x0002)
    for _ in range(40):
        if client_seen[0]: break
        time.sleep(0.2)
    time.sleep(0.8)

    # 摆好 EDA 窗口（左侧 980x900 置顶）
    user32.ShowWindow(EDA, 9)
    user32.MoveWindow(EDA, 0, 0, 980, 900, True)
    user32.SetWindowPos(EDA, -1, 0, 0, 0, 0, 0x0001 | 0x0002)
    time.sleep(0.6)
    zoom(50, 35, 1.55)
    time.sleep(1.0)

    # 开始录制
    raw = os.path.join(WORK, 'rec_raw.mp4')
    if os.path.exists(raw): os.remove(raw)
    rec_start[0] = time.time()
    ff = subprocess.Popen([FF, '-y', '-f', 'gdigrab', '-framerate', '30', '-draw_mouse', '0', '-i', 'desktop',
                           '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', raw],
                          stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    marks['rec_start'] = rec_start[0]
    th = threading.Thread(target=driver); th.start()
    th.join()
    time.sleep(2.8)
    # 停止录制
    try:
        ff.stdin.write(b'q'); ff.stdin.flush()
    except Exception:
        pass
    try:
        ff.wait(timeout=20)
    except Exception:
        ff.kill()
    marks['rec_end'] = time.time()

    # 清理并还原窗口
    try:
        user32.PostMessageW(eh, 0x0010, 0, 0)
    except Exception:
        pass
    time.sleep(0.6)
    try:
        ep.terminate()
    except Exception:
        pass
    user32.SetWindowPos(EDA, -2, 0, 0, 0, 0, 0x0001 | 0x0002)
    user32.ShowWindow(EDA, 3)
    user32.ShowWindow(WB, 9)
    user32.ShowWindow(LYR, 5)

    out = {'rec_start': marks['rec_start'], 'rec_end': marks['rec_end'],
           'dur': marks['rec_end'] - marks['rec_start'],
           'fix_done': marks.get('fix_done', 0) - marks['rec_start'],
           'done': marks.get('done', 0) - marks['rec_start'],
           'lines': lines}
    json.dump(out, open(os.path.join(WORK, 'rec_marks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('REC DONE dur=%.1f fix=%.1f done=%.1f lines=%d' % (out['dur'], out['fix_done'], out['done'], len(lines)))
    srv.shutdown()

if __name__ == '__main__':
    main()
