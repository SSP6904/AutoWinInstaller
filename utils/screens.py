import os
import time
import sys
from textual import on
from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import RadioButton, Header, Label, TabbedContent, TabPane, RadioSet, Static, RichLog, Input
from utils.handlers import WriteDiskScript, GetDiskNumbers, RunStreamCommand, DeleteDiskScript, FindFile, ClipboardInput

# Global variables
root_path = os.path.expandvars("%SYSTEMROOT%")
bcdboot = root_path + "\\System32\\bcdboot.exe"
diskpart = root_path + "\\System32\\diskpart.exe"
dism = root_path + "\\System32\\dism.exe"
efiPartitionLetter = "W"
bootPartitionLetter = "V"
windowsPartitionLetter = "R"
disk_type: str = "MBR"
disk_number: int = -1

wim_file_path: str = "path_goes_here"
wim_index: int = -1

class PartitionSetup(Screen):
    def compose(self) -> ComposeResult:
        yield Header()
        with TabbedContent(id="tabs"):
            with TabPane("Identify your disk", id="get_disk"):
                yield Label("Make sure that you have backed up any important data from your hard disk before you continue forward!", id="disclaimer_msg")
                yield Label("Here is your current active disks. Please select one of them below!")
                with RadioSet(id="disk_ids"):
                    DisksList = GetDiskNumbers()
                    for item in DisksList:
                        yield RadioButton(f"Disk {item}", id=f"disk_{item}")
            with TabPane("Partition type", id="partition_screen", disabled=True):
                yield Label("What partition scheme will you be using?")
                with RadioSet(id="scheme_types"):
                    yield RadioButton("MBR", id="type_mbr")
                    yield RadioButton("GPT", id="type_gpt")
            with TabPane("Confirm changes", id="confirm_screen", disabled=True):
                yield Label("Please confirm your changes below before you write them to the disk!")
                yield Static(classes="break-line")
                yield Label(f"Disk number: {str(disk_number)}", id="selected_num")
                yield Static(classes="break-line")
                yield Label(f"Partition type: {disk_type}", id="selected_type")
                yield Static(classes="break-line")
                yield Static(classes="break-line")
                with RadioSet(id="confirm_changes"):
                    yield RadioButton("Yes", id="yes")
                    yield RadioButton("No", id="no")
    @on(RadioSet.Changed, "#disk_ids")
    def radio_changed_1(self, event: RadioSet.Changed) -> None:
        global disk_number
        if event.pressed and event.pressed.id:
            disk_number = int(event.pressed.id.split("_", maxsplit=1)[1])
            self.query_one("#confirm_screen #selected_num", Label).update(f"Disk number: {str(disk_number)}")
            self.query_one("#partition_screen", TabPane).disabled = False
    @on(RadioSet.Changed, "#scheme_types")
    def radio_changed_2(self, event: RadioSet.Changed) -> None:
        global disk_type
        if event.pressed and event.pressed.label:
            disk_type = event.pressed.label
            self.query_one("#confirm_screen #selected_type", Label).update(f"Partition type: {disk_type}")
            self.query_one("#confirm_screen", TabPane).disabled = False
    @on(RadioSet.Changed, "#confirm_changes")
    def radio_changed_3(self, event: RadioSet.Changed) -> None:
        if event.pressed.id == "yes":
            self.query_one("#yes", RadioButton).disabled = True
            self.query_one("#no", RadioButton).disabled = True
            time.sleep(5)
            self.app.pop_screen()
            self.app.push_screen(PartitionSetupLog())
        if event.pressed.id == "no":
            self.app.pop_screen()
    def on_mount(self) -> None:
        self.title = "Automated Windows Installer"
        self.sub_title = "Configure the disk partitions"
        self.query_one("#disclaimer_msg", Label).styles.color = "yellow"
        self.query_one("#disclaimer_msg", Label).styles.text_align = "center"

class PartitionSetupLog(Screen):
    def compose(self) -> ComposeResult:
        yield Header()
        yield RichLog(highlight=True, markup=True)
    def on_mount(self) -> None:
        self.title = "Automated Windows Installer"
        self.sub_title = "Writing the changes"
        self.run_worker(self.AddChanges())
    async def AddChanges(self) -> None:
        log_widget = self.query_one(RichLog)
        log_widget.write("[bold green]Starting live command...[/]")
        if disk_type == "MBR":
            script_mbr = WriteDiskScript(
                "select disk " + str(disk_number) + "\n"
                "clean\n"
                "convert mbr \n"
                "create part primary size=100\n"
                "format fs=ntfs label=SYSTEM quick\n"
                "assign letter " + bootPartitionLetter + "\n"
                "active\n"
                "create par primary\n"
                "format fs=ntfs label=Windows quick\n"
                "assign letter " + windowsPartitionLetter + "\n"
                "exit"
            )
            action_mbr = await RunStreamCommand([diskpart, "/s", script_mbr])
            if action_mbr.stdout:
                async for line in action_mbr.stdout:
                    decoded = line.decode().rstrip()
                    print(decoded)
                    log_widget.write(decoded)
            await action_mbr.wait()
            if action_mbr.returncode != 0:
                sys.exit(f"Command failed with error code: {action_mbr.returncode}")
            log_widget.write("[bold red]Command finished.[/]")
            DeleteDiskScript()
            time.sleep(5)
            self.app.pop_screen()
        if disk_type == "GPT":
            script_gpt = WriteDiskScript(
                "select disk " + str(disk_number) + "\n"
                "clean\n"
                "convert gpt\n"
                "create part EFI size=500\n"
                "format fs=fat32 label=EFI quick\n"
                "assign letter " + efiPartitionLetter + "\n"
                "create par primary\n"
                "format fs=ntfs label=Windows quick\n"
                "assign letter " + windowsPartitionLetter + "\n"
                "exit"
            )
            action_gpt = await RunStreamCommand([diskpart, "/s", script_gpt])
            if action_gpt.stdout:
                async for line in action_gpt.stdout:
                    decoded = line.decode().rstrip()
                    print(decoded)
                    log_widget.write(decoded)
            await action_gpt.wait()
            if action_gpt.returncode != 0:
                sys.exit(f"Command failed with error code: {action_gpt.returncode}")
            log_widget.write("[bold red]Command finished.[/]")
            DeleteDiskScript()
            time.sleep(5)
            self.app.pop_screen()

class WriteImageFile(Screen):
    def compose(self) -> ComposeResult:
        yield Header()
        with TabbedContent(id="tabs"):
            with TabPane("Identify your image file", id="get_wim"):
                yield Label("Please add the path name to where your image file is located at!")
                yield ClipboardInput(placeholder="Path goes here!", type="text", id="input_path", validate_on=["submitted"], valid_empty=False)
            with TabPane("Select your index version", id="get_index", disabled=True):
                yield RichLog(highlight=True, markup=True, id="wim_output")
                yield Input(placeholder="Index number goes here!", type="integer", id="input_num", validate_on=["submitted"], valid_empty=False)
            with TabPane("Confirm your changes", id="confirm_screen", disabled=True):
                yield Label("Please confirm your changes below before you write them to the disk!")
                yield Static(classes="break-line")
                yield Label(f"Image file: {wim_file_path}", id="selected_img")
                yield Static(classes="break-line")
                yield Label(f"Partition type: {disk_type}", id="selected_type")
                yield Static(classes="break-line")
                yield Label(f"Index number: {wim_index}", id="selected_index")
                yield Static(classes="break-line")
                yield Static(classes="break-line")
                with RadioSet(id="confirm_changes"):
                    yield RadioButton("Yes", id="yes")
                    yield RadioButton("No", id="no")
    @on(Input.Submitted, "#input_path")
    def input_changed_1(self, event: Input.Submitted) -> None:
        global wim_file_path
        if event.input and event.input.value:
            search_file = FindFile(event.input.value)
            if not search_file:
                sys.exit("The image file does not exist! Please try again!")
            wim_file_path = event.input.value
            self.query_one("#confirm_screen #selected_img", Label).update(f"Image file: {wim_file_path}")
            self.query_one("#get_index", TabPane).disabled = False
    @on(Input.Submitted, "#input_num")
    def input_changed_2(self, event: Input.Submitted) -> None:
        global wim_index
        if event.input and event.input.value:
            wim_index = int(event.input.value)
            self.query_one("#confirm_screen #selected_index", Label).update(f"Index number: {wim_index}")
            self.query_one("#confirm_screen", TabPane).disabled = False
    @on(RadioSet.Changed, "#confirm_changes")
    def radio_changed_3(self, event: RadioSet.Changed) -> None:
        if event.pressed.id == "yes":
            self.query_one("#yes", RadioButton).disabled = True
            self.query_one("#no", RadioButton).disabled = True
            time.sleep(5)
            self.app.pop_screen()
            self.app.push_screen(WriteImageFileLog())
        if event.pressed.id == "no":
            self.app.pop_screen()
    def on_mount(self) -> None:
        self.title = "Automated Windows Installer"
        self.sub_title = "Write the image file"
    @on(TabbedContent.TabActivated, "#tabs")
    def tab_changed_1(self, event: TabbedContent.TabActivated) -> None:
        if event.pane.id == "get_index":
            self.run_worker(self.SearchImageFile())
    async def SearchImageFile(self) -> None:
        log_widget = self.query_one("#wim_output", RichLog)
        log_widget.write("[bold green]Starting live command...[/]")
        action_search = await RunStreamCommand([dism, "/Get-WimInfo", "/WimFile:" + wim_file_path])
        if action_search.stdout:
            async for line in action_search.stdout:
                decoded = line.decode().rstrip()
                log_widget.write(decoded)
        await action_search.wait()
        log_widget.write("[bold red]Command finished.[/]")

class WriteImageFileLog(Screen):
    def compose(self) -> ComposeResult:
        yield Header()
        yield RichLog(highlight=True, markup=True)
    def on_mount(self) -> None:
        self.title = "Automated Windows Installer"
        self.sub_title = "Writing the changes"
        self.run_worker(self.AddChanges())
    async def AddChanges(self) -> None:
        global disk_type
        log_widget = self.query_one(RichLog)
        log_widget.write("[bold green]Starting live command...[/]")
        if disk_type == "MBR":
            action_img_1 = await RunStreamCommand([dism, "/apply-image", "/imagefile:" + wim_file_path, "/index:" + str(wim_index), "/applydir:" + windowsPartitionLetter + ":\\"])
            if action_img_1.stdout:
                async for line in action_img_1.stdout:
                    decoded = line.decode().rstrip()
                    print(decoded)
                    log_widget.write(decoded)
            await action_img_1.wait()
            if action_img_1.returncode != 0:
                sys.exit(f"Command failed with error code: {action_img_1.returncode}")
            log_widget.write("[bold red]Command finished.[/]")
            time.sleep(5)
            action_boot_1 = await RunStreamCommand([bcdboot, windowsPartitionLetter + ":\\Windows", "/s", bootPartitionLetter + ":", "/f", "BIOS"])
            if action_boot_1.stdout:
                async for line in action_boot_1.stdout:
                    decoded = line.decode().rstrip()
                    print(decoded)
                    log_widget.write(decoded)
            await action_boot_1.wait()
            if action_boot_1.returncode != 0:
                sys.exit(f"Command failed with error code: {action_boot_1.returncode}")
            log_widget.write("[bold red]Command finished.[/]")
            time.sleep(5)
            self.app.pop_screen()
        if disk_type == "GPT":
            action_img_2 = await RunStreamCommand([dism, "/apply-image", "/imagefile:" + wim_file_path, "/index:" + str(wim_index), "/applydir:" + windowsPartitionLetter + ":\\"])
            if action_img_2.stdout:
                async for line in action_img_2.stdout:
                    decoded = line.decode().rstrip()
                    print(decoded)
                    log_widget.write(decoded)
            await action_img_2.wait()
            if action_img_2.returncode != 0:
                sys.exit(f"Command failed with error code: {action_img_2.returncode}")
            log_widget.write("[bold red]Command finished.[/]")
            time.sleep(5)
            action_boot_2 = await RunStreamCommand([bcdboot, windowsPartitionLetter + ":\\Windows", "/s", efiPartitionLetter + ":", "/f", "UEFI"])
            if action_boot_2.stdout:
                async for line in action_boot_2.stdout:
                    decoded = line.decode().rstrip()
                    print(decoded)
                    log_widget.write(decoded)
            await action_boot_2.wait()
            if action_boot_2.returncode != 0:
                sys.exit(f"Command failed with error code: {action_boot_2.returncode}")
            log_widget.write("[bold red]Command finished.[/]")
            time.sleep(5)
            self.app.pop_screen()