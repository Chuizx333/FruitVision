# -*- mode: python ; coding: utf-8 -*-
"""
FruitVision PyInstaller 打包配置
打包命令: pyinstaller FruitVision.spec --clean --noconfirm
"""
from PyInstaller.utils.hooks import collect_all, collect_submodules

# ---- 数据文件 ----
datas = [
    ('src', 'src'),
    ('models', 'models'),
]

# ---- 动态收集 gradio 依赖 ----
tmp_ret = collect_all('gradio')
datas += tmp_ret[0]
binaries = tmp_ret[1]
hiddenimports = tmp_ret[2]

# ---- 核心深度学习库 ----
hiddenimports += [
    'torch', 'torchvision', 'torchvision.models', 'torchvision.transforms',
    'PIL', 'PIL.Image', 'PIL.ImageDraw', 'PIL.ImageFont',
    'cv2', 'numpy', 'matplotlib', 'matplotlib.backends.backend_agg',
    'seaborn', 'sklearn', 'sklearn.metrics', 'sklearn.metrics._classification',
    'pandas', 'tqdm',
]

# ---- pywebview 桌面窗口 ----
hiddenimports += [
    'webview', 'webview.platforms', 'webview.platforms.edgechromium',
    'webview.js', 'webview.guilib',
    'clr', 'clr_loader', 'pythonnet',
    'bottle',
]

# ---- gradio 路由模块 ----
hiddenimports += collect_submodules('gradio')

# ---- urllib (pywebview 内部会用到) ----
hiddenimports += ['urllib.request', 'urllib.error', 'urllib.parse']

# ---- 排除不必要的大型模块以减小体积 ----
excludes = [
    'tkinter', 'tkinter.ttk',
    'matplotlib.tests', 'matplotlib.testing',
    'torch.cuda',                     # 如果只用 CPU 可以排除
    'scipy', 'IPython', 'jupyter',
    'notebook', 'nbconvert',
]

# ---- 分析 ----
a = Analysis(
    ['desktop_app.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

# ---- 单文件 exe ----
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='FruitVision',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,                        # 不显示控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='FruitVision.ico',               # 应用图标
)
