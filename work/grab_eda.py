import ctypes, time
from ctypes import wintypes
from PIL import ImageGrab
user32=ctypes.windll.user32
hwnd=329238
user32.MoveWindow(hwnd,0,0,1440,860,True)
user32.ShowWindow(hwnd,9)  # SW_RESTORE
user32.SetForegroundWindow(hwnd)
time.sleep(1.2)
im=ImageGrab.grab()
im.save('eda_view.png')
print(im.size)
