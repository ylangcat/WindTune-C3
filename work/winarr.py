import ctypes, time, sys
user32=ctypes.windll.user32
SW_HIDE=0; SW_SHOW=5; SW_RESTORE=9
EDA=461312; LYR=329286
def place(h,x,y,w,hgt,top=False):
    user32.ShowWindow(h, SW_RESTORE if not top else SW_SHOW)
    user32.MoveWindow(h,x,y,w,hgt,True)
    if top:
        user32.SetWindowPos(h,-1,0,0,0,0,0x0001|0x0002)
    else:
        user32.SetWindowPos(h,0,0,0,0,0,0x0004)
mode=sys.argv[1] if len(sys.argv)>1 else 'arrange'
if mode=='arrange':
    user32.ShowWindow(LYR, SW_HIDE)
    place(EDA,0,0,980,900)
    user32.SetForegroundWindow(EDA)
    time.sleep(0.8)
elif mode=='restore':
    try: user32.ShowWindow(LYR, SW_SHOW)
    except Exception as e: print(e)
    user32.ShowWindow(EDA, 3)  # maximize
else:
    pass
time.sleep(0.5)
from PIL import ImageGrab
im=ImageGrab.grab(); im.save(sys.argv[2] if len(sys.argv)>2 else 'desk_test.png'); print(im.size)
