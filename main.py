import sys
import ctypes
from textual.app import App, ComposeResult
from textual.widgets import RadioButton, RadioSet, Header
from utils.screens import PartitionSetup, WriteImageFile
from utils.handlers import is_admin


class MainApp(App):
    CSS = """
    Screen {align: center middle;layout: vertical;}
    Button {align: center middle;border: none;min-width: 0;height: 1;}
    RadioSet {width: 100%;}
    PopupModal {align: center middle;}
    #dialog {padding: 1;border: $primary;}
    TabbedContent {height: 100%;}
    TabPane {padding: 1 2;}
    .break-line {height: 1;}
    """
    BINDINGS = [
        ("ctrl+v", "custom_paste", "Paste"),
        ("shift+insert", "custom_paste", "Paste"),
    ]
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
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        sys.exit()
    app = MainApp()
    app.ALLOW_SELECT = False
    app.run()
