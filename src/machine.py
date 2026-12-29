"""Facts about the laptop during a model run (Windows only; elsewhere the values are None).

Memory measure: peak working set, the most physical memory that Ollama's processes have
used, added together. It does not include swap. Peak committed memory is saved beside it.
"""
import ctypes
import json
import platform
import subprocess

HARDWARE = """$c = Get-CimInstance Win32_Processor | Select-Object -First 1
$s = Get-CimInstance Win32_ComputerSystem
@{processor=$c.Name.Trim(); cores=$c.NumberOfCores; threads=$c.NumberOfLogicalProcessors;
  memory_bytes=$s.TotalPhysicalMemory;
  graphics=@(Get-CimInstance Win32_VideoController | ForEach-Object Name)} | ConvertTo-Json"""
MEMORY = """@(Get-Process | Where-Object { $_.Name -match '^(ollama|llama)' } | ForEach-Object {
  @{name=$_.Name; peak_working_set_bytes=$_.PeakWorkingSet64;
    peak_committed_bytes=$_.PeakPagedMemorySize64} }) | ConvertTo-Json"""


def ask_windows(script):
    if platform.system() != "Windows":
        return None
    done = subprocess.run(["powershell", "-NoProfile", "-Command", script],
                          capture_output=True, text=True, timeout=60)
    return json.loads(done.stdout) if done.returncode == 0 and done.stdout.strip() else None


def hardware():
    return {"system": platform.platform(), "python": platform.python_version(),
            **(ask_windows(HARDWARE) or {})}


def power():
    """Plugged in or on battery, and the battery percentage, at this moment."""
    if platform.system() != "Windows":
        return None
    status = (ctypes.c_ubyte * 12)()
    if not ctypes.windll.kernel32.GetSystemPowerStatus(status):
        return None
    return {"plugged_in": {0: False, 1: True}.get(status[0]),
            "battery_percent": None if status[2] == 255 else status[2]}


def peak_memory():
    """Read this before the model is unloaded, because its process ends then."""
    found = ask_windows(MEMORY)
    if not found:
        return None
    found = found if isinstance(found, list) else [found]
    return {"measure": "sum of the peak working sets of the Ollama processes",
            "peak_working_set_bytes": sum(p["peak_working_set_bytes"] for p in found),
            "peak_committed_bytes": sum(p["peak_committed_bytes"] for p in found),
            "processes": found}
