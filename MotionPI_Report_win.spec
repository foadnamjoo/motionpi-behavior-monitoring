# PyInstaller spec for MotionPI Report on Windows — double-click exe that starts server + opens browser.
# Build on Windows: pyinstaller --clean MotionPI_Report_win.spec
# Output: dist/MotionPI Report.exe (single file)

block_cipher = None

# Data files to bundle (HTML and assets at _MEIPASS root for send_file)
datas = [('report_app.html', '.'), ('help.html', '.'), ('cat-loader.png', '.')]

# Windows has no system IANA timezone database; bundle the tzdata package
# so ZoneInfo("America/Denver") works. Requires: pip install tzdata
from PyInstaller.utils.hooks import collect_data_files
datas += collect_data_files('tzdata')

# Modules PyInstaller may not detect
hiddenimports = [
    'flask',
    'pymongo',
    'matplotlib',
    'matplotlib.backends.backend_agg',
    'python_dotenv',
    'mongodb_query',
    'report_server',
    'zoneinfo',
    'tzdata',
]

a = Analysis(
    ['launch_report_app.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='MotionPI Report',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,   # No terminal window (double-click app)
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
