import json,base64,subprocess,sys
args=json.loads(sys.argv[1]); outpath=sys.argv[2]
session=sys.argv[3] if len(sys.argv)>3 else 'a5728dd9-ad01-40a3-a95e-db20e7fcfb9b'
r=subprocess.run(['lceda-pro.exe','invoke','--session',session,'--code-file','ZOOMSHOT.js','--args',json.dumps(args),'--timeout','25000'],capture_output=True,text=True,encoding='utf-8',errors='replace')
s=r.stdout; i=s.find('{'); j=s.rfind('}')
d=json.loads(s[i:j+1]); v=d.get('value') or {}
if v.get('b64'):
    open(outpath,'wb').write(base64.b64decode(v['b64'])); print(outpath,v.get('size'))
else: print('ERR',d)
