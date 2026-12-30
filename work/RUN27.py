import json,subprocess,sys,os
exe='lceda-pro.exe'; sess=os.environ.get('EDA_SESS','f4ee04f6-3594-40ef-b799-8bc8761c9a6c')
f=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else None
r=subprocess.run([exe,'invoke','--session',sess,'--code-file',f,'--timeout',sys.argv[3] if len(sys.argv)>3 else '30000'],capture_output=True,text=True,encoding='utf-8',errors='replace')
s=r.stdout; i=s.find('{'); j=s.rfind('}')
if i<0: print('NOJSON', s[:1500], r.stderr[:500]); sys.exit(1)
try:
    d=json.loads(s[i:j+1])
except Exception as e:
    print('BAD',e,s[:800]); sys.exit(1)
if out:
    open(out,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False))
    print('wrote',out, str(d)[:300])
else:
    print(json.dumps(d,ensure_ascii=False)[:4000])
