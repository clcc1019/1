#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
ROOT = r'C:\Users\13703\Desktop\购物系统\backend'
STATIC_DIR = os.path.join(ROOT, 'static')
print(f"Static dir exists: {os.path.isdir(STATIC_DIR)}")
print(f"Static path: {STATIC_DIR}")
