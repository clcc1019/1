import re

with open(r'C:\Users\13703\Desktop\购物系统\backend\app.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Remaining fixes
remaining = {
    '闇€瑕佺鐞嗗憳鏉冮檺': '需要管理员权限',
    '閭璇风爜鏃犳晥': '邀请码无效',
    '璇ラ個璇风爜宸茶揪閭璇蜂汉鏁颁笂闄': '该邀请码已达邀请人数上限',
    '璐拱鎴愬姛': '购买成功',
    '鎵嬫満鍙峰凡琚叾浠栫敤鎴蜂娇鐢': '手机号已被其他用户使用',
    '涓嶈兘鍒犻櫎鑷繁': '不能删除自己',
    '璐墿杩斿埄绯荤粺 - 鍚巆': '购物返利系统 - 后端',
    '纭爣鍑嗗簱, 鏃犻渶瀹夎浠讳綍渚濊禆': '纯标准库, 无需安装任何依赖',
}

for garbled, correct in remaining.items():
    if garbled in text:
        text = text.replace(garbled, correct)
        print(f'FIXED: {correct}')

# Also check for any garbled-looking 'msg' strings
lines = text.split('\n')
for i, line in enumerate(lines):
    if 'msg' in line and any(ord(c) > 127 and c not in '，。！？、：；（）【】""''…—\u3000' for c in line):
        # Check if this line contains garbled Chinese
        for c in line:
            if ord(c) > 0x4e00 and ord(c) > 0x9fff and ord(c) > 0x3000:
                break
        else:
            # Might have garbled text
            import re as re2
            matches = re2.findall(r'[\u0100-\u024f\u0080-\u00ff]{3,}', line)
            if matches:
                print(f'Line {i+1} might still have garbled: {line[:100]}')

with open(r'C:\Users\13703\Desktop\购物系统\backend\app.py', 'w', encoding='utf-8') as f:
    f.write(text)
print('Done writing')

# Test import
import sys
sys.path.insert(0, r'C:\Users\13703\Desktop\购物系统\backend')
try:
    from app import init_db
    print('IMPORT SUCCESS!')
except SyntaxError as e:
    print(f'Syntax Error: {e}')
except Exception as e:
    print(f'Import Error: {e}')
