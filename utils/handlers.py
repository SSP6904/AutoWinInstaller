import subprocess
import datetime

def RunCommand(cmd: str):
    try:
        subprocess.run([cmd], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Command failed with error code: {e.returncode}")
    except FileNotFoundError:
        print("The specified Windows executable could not be found.")

def WriteDiskScript(content: str):
    file_name = "diskpart_script.txt"
    with open(file_name, "w") as file:
        file.write(content)
        return file_name
