import sys
import os
import platform
import shutil
import subprocess

print("=" * 55)
print("       SMARTWASTE VISION - ENVIRONMENT AUDIT")
print("=" * 55)

print("\n[1] SYSTEM")
print("OS:", platform.platform())
print("Architecture:", platform.machine())
print("Python:", sys.version)
print("CPU:", platform.processor())
print("Logical CPU cores:", os.cpu_count())

print("\n[2] RAM")
try:
    import psutil
    ram = psutil.virtual_memory()
    print("Total:", round(ram.total / 1024**3, 2), "GB")
    print("Available:", round(ram.available / 1024**3, 2), "GB")
except ImportError:
    print("psutil not installed")

print("\n[3] DISK")
disk = shutil.disk_usage(".")
print("Free space:", round(disk.free / 1024**3, 2), "GB")

print("\n[4] PYTORCH AND CUDA")
try:
    import torch
    print("PyTorch:", torch.__version__)
    print("CUDA available:", torch.cuda.is_available())
    if torch.cuda.is_available():
        print("CUDA version:", torch.version.cuda)
        for i in range(torch.cuda.device_count()):
            print("GPU:", torch.cuda.get_device_name(i))
            print("VRAM:",
                  round(torch.cuda.get_device_properties(i).total_memory / 1024**3, 2),
                  "GB")
except ImportError:
    print("PyTorch: Not installed")

print("\n[5] ULTRALYTICS")
try:
    import ultralytics
    print("Version:", ultralytics.__version__)
except ImportError:
    print("Ultralytics: Not installed")

print("\n[6] GRAPHICS ADAPTERS")
try:
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command",
         "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"],
        capture_output=True, text=True, timeout=20
    )
    print(result.stdout.strip() or "GPU information unavailable")
except Exception as error:
    print("Could not retrieve GPU information:", error)

print("\n" + "=" * 55)
print("ENVIRONMENT AUDIT FINISHED")
print("=" * 55)
