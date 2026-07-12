import os
import sys
from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import RadioButton, RadioSet, Header, Static, Label
from utils.handlers import WriteDiskScript, RunCommand

# Global variables
root_path = os.path.expandvars("%SYSTEMROOT%")
bcdboot = root_path + "\\System32\\bcdboot.exe"
diskpart = root_path + "\\System32\\diskpart.exe"
dism = root_path + "\\System32\\dism.exe"
efiPartitionLetter = "W"
bootPartitionLetter = "V"
windowsPartitionLetter = "R"

class PartitionSetup(Screen):
    def compose(self) -> ComposeResult:
        yield Header()
        yield Label("This page was left intentionally blank.")
        yield Label("Press the enter to exit.")
    def on_mount(self) -> None:
        self.title = "Automated Windows Installer"
        self.sub_title = "Configure the disk partitions"
    def _on_key(self, event) -> None:
        if event.key == "enter":
            sys.exit(0)

class WriteImageFile(Screen):
    def compose(self) -> ComposeResult:
        yield Header()
        yield Label("This page was left intentionally blank.")
        yield Label("Press the enter to exit.")
    def on_mount(self) -> None:
        self.title = "Automated Windows Installer"
        self.sub_title = "Write the image file"
    def _on_key(self, event) -> None:
        if event.key == "enter":
            sys.exit(0)

