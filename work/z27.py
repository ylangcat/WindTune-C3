import json,base64,subprocess,sys,time
mode=sys.argv[1]; out=sys.argv[2]
exe='lceda-pro.exe'; sess='f4ee04f6-3594-40ef-b799-8bc8761c9a6c'
if mode=='region':
    x1,y1,x2,y2=map(float,sys.argv[3:7])
    subprocess.run([exe,'invoke','--session',sess,'--code-file','ZT.js','--args',json.dumps({'x1':x1,'x2':x2,'y1':y1,'y2':y2}),'--timeout','15000'],capture_output=True,text=True)
elif mode=='zoom':
    x,y,sc=float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])
    subprocess.run([exe,'invoke','--session',sess,'--code-file','ZOOMTO.js','--args',json.dumps({'x':x,'y':y,'scale':sc}),'--timeout','15000'],capture_output=True,text=True)
elif mode=='all':
    open('_all.js','w').write("await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',30000);await eda.dmt_EditorControl.zoomToAllPrimitives();return 1;")
    subprocess.run([exe,'invoke','--session',sess,'--code-file','_all.js','--timeout','15000'],capture_output=True,text=True)
time.sleep(1.0)
r=subprocess.run([exe,'invoke','--session',sess,'--code-file','SHOT_ONLY.js','--timeout','20000'],capture_output=True,text=True,encoding='utf-8',errors='replace')
s=r.stdout; i=s.find('{'); j=s.rfind('}')
try:
    d=json.loads(s[i:j+1]); v=d.get('value') or {}
except Exception as e:
    print('ERR',e,s[:400]); sys.exit(1)
if v.get('b64'):
    open(out,'wb').write(base64.b64decode(v['b64'])); print(out,v.get('size'))
else: print('ERR',d)
