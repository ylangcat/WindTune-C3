import json,base64,subprocess,sys,time
x,y,sc,out=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
exe='lceda-pro.exe'; sess='a5728dd9-ad01-40a3-a95e-db20e7fcfb9b'
subprocess.run([exe,'invoke','--session',sess,'--code-file','ZOOMTO.js','--args',json.dumps({'x':x,'y':y,'scale':sc}),'--timeout','15000'],capture_output=True,text=True)
time.sleep(0.4)
r=subprocess.run([exe,'invoke','--session',sess,'--code-file','SHOT_ONLY.js','--timeout','20000'],capture_output=True,text=True,encoding='utf-8',errors='replace')
s=r.stdout; i=s.find('{'); j=s.rfind('}')
d=json.loads(s[i:j+1]); v=d.get('value') or {}
if v.get('b64'):
    open(out,'wb').write(base64.b64decode(v['b64'])); print(out,v.get('size'))
else: print('ERR',d)
