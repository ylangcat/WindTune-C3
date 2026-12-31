# -*- coding: utf-8 -*-
"""允许 `python -m boardlens ...` 直接运行。"""
import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
