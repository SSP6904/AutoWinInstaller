import os
import sys
from rich.text import Text
from textual.app import App, ComposeResult
from textual.widgets import RadioButton, RadioSet, Header, Static
from utils.screens import PartitionSetup, WriteImageFile

class MainApp(App):
    CSS_PATH = "./utils/styles.tcss"
    def compose(self) -> ComposeResult:
        yield Header()
        with RadioSet():
            yield RadioButton("Configure the disk partitions", id="configure_disk")
            yield RadioButton("Write the image file", id="write_image")
            yield RadioButton("Quit the application", id="quit_app")
    def on_mount(self) -> None:
        self.title = "Automated Windows Installer"
        self.sub_title = "Main menu"
        self.query_one(RadioSet).focus()
    def on_radio_set_changed(self, event: RadioSet.Changed) -> None:
        if event.pressed.id == "configure_disk":
            self.push_screen(PartitionSetup())
        if event.pressed.id == "write_image":
            self.push_screen(WriteImageFile())
        if event.pressed.id == "quit_app":
            sys.exit(0)

if __name__ == "__main__":
    app = MainApp()
    app.run()