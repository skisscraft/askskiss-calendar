# -*- coding: utf-8 -*-
"""页面输出：CAL_FAST=1 时只写 HTML（由 build.py 统一打印）；否则逐页打印 PDF + 预览 PNG。"""
import os, subprocess
def emit(html_path, prev_path=None):
    if os.environ.get('CAL_FAST'): return
    base = os.path.splitext(os.path.abspath(html_path))[0]
    subprocess.run([os.environ.get('CHROME', 'google-chrome'), '--headless', '--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage', '--no-pdf-header-footer',
                    f'--print-to-pdf={base}.pdf', f'file://{base}.html'], check=True, capture_output=True)
    if prev_path: subprocess.run(['pdftoppm', '-r', '170', '-png', '-singlefile', f'{base}.pdf', prev_path], check=True)
