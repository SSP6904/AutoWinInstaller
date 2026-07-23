import subprocess
import sys
import ctypes
import asyncio
import wmi
import os
import pyperclip
from textual.widgets import Input

def RunCommand(cmd: any):
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result
    except subprocess.CalledProcessError as e:
        sys.exit(f"Command failed with error code: {e.returncode}")
    except FileNotFoundError:
        sys.exit("The specified Windows executable could not be found.")
    except OSError as e:
        sys.exit(e.strerror)
async def RunStreamCommand(cmd: any):
    process = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT
    )
    return process
def WriteDiskScript(content: str) -> str:
    file_name = "diskpart_script.txt"
    with open(file_name, "w") as file:
        file.write(content)
        return file_name
def DeleteDiskScript() -> None:
    file_name = "diskpart_script.txt"
    os.remove(file_name)
def FindFile(file: str) -> bool:
    if os.path.exists(file):
        return True
    return False
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except AttributeError:
        return False
def GetDiskNumbers():
    winAPI = wmi.WMI()
    disk_numbers = []
    for disk in winAPI.Win32_DiskDrive():
        disk_ids = disk.DeviceID.split("PHYSICALDRIVE")[-1]
        if disk_ids.isdigit():
            disk_numbers.append(int(disk_ids))
    return sorted(disk_numbers)
class ClipboardInput(Input):
    BINDINGS = [
        ("ctrl+v", "custom_paste", "Paste"),
        ("shift+insert", "custom_paste", "Paste"),
    ]
    def action_custom_paste(self) -> None:
        try:
            text_to_paste = pyperclip.paste()
            if text_to_paste:
                self.insert_text_at_cursor(text_to_paste)
        except Exception as e:
            self.notify(f"Clipboard paste failed: {e}", severity="error")