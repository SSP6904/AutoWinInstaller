---
title: Known Issues
description: While the application functions pretty well, there is a few issues that I'm trying to fix with it. Below is a list of issues that are present with this application and what you need to do in order to fix them!
---
## x86-bit version
I can't really say for sure if this is indeed true or not. While I was testing the program, the Win32 version doesn't run the CLI programs that it needs for the installer process! This includes the following programs.

- `Diskpart`
- `DISM`
- `BCDBoot`

Currently, there isn't a fix for this issue, but this will be looked into later on! For now, you should only this program on a 64-bit based system until a fix has been determined for the 32-bit version!