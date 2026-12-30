# -*- coding: utf-8 -*-
import base64, json, sys, os
M = 39.3700787
def data_uri(png):
    return 'data:image/png;base64,' + base64.b64encode(open(png,'rb').read()).decode()
TPL = """const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
const M=%f;
const DATA='%s';
const r=await eda.pcb_PrimitiveObject.create(%d, %s, %s, DATA, %s, %s, %d, %s, '%s', false);
const out={id:r&&r.getState_PrimitiveId? r.getState_PrimitiveId():String(r),
 x:r&&r.getState_TopLeftX? r.getState_TopLeftX():null, y:r&&r.getState_TopLeftY? r.getState_TopLeftY():null,
 w:r&&r.getState_Width? r.getState_Width():null, h:r&&r.getState_Height? r.getState_Height():null,
 L:r&&r.getState_Layer? r.getState_Layer():null, rot:r&&r.getState_Rotation? r.getState_Rotation():null,
 mir:r&&r.getState_Mirror? r.getState_Mirror():null};
await new Promise(r=>setTimeout(r,400));
const sv=await eda.pcb_Document.save();
return {out, sv};
"""
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'one':
        # python gen_art_js.py one layer x_left y_bottom size idx [mirror] [rot] [out.js]
        layer=int(sys.argv[2]); x=float(sys.argv[3]); yb=float(sys.argv[4]); s=float(sys.argv[5]); idx=sys.argv[6]
        mir=sys.argv[7] if len(sys.argv)>7 else 'false'
        rot=int(sys.argv[8]) if len(sys.argv)>8 else 0
        fn=sys.argv[9] if len(sys.argv)>9 else 'ART_ONE.js'
        top=float(sys.argv[10]) if len(sys.argv)>10 else yb+s
        png='art_png/a%s.png'%idx
        js=TPL%(M, data_uri(png), layer, round(x*M,2), round(top*M,2), round(s*M,2), round(s*M,2), rot, mir, os.path.basename(png))
        open(fn,'w',encoding='utf-8').write(js)
        print('wrote',fn,len(js))
