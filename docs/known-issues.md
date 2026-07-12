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

## Visual C++ Redistributable for Visual Studio 2015-2019

> [!IMPORTANT]
>
> As of right now, the program no longer requires the Visual Studio Redistributable library as a fix has been added to the source code and you are free to run it without the library installed! If any issues come up because of that, please submit an issue to this repository so that I can add a fix for it!

As of the writing for this page, I've haven't found the correct version for the Redistributable library. Most of the older versions are only available through the Visual Studio Account system. However, you can use one the links below that might be able to help out in resolving the `VCRUNTIME140_1.dll` error message. Any suggestions or solutions about this issue are welcomed and you are allowed to tell me what they are! :blush:

### Download links
- [Redistributable 64-bit (Microsoft)]
- [Redistributable 32-bit (Microsoft)]

[Redistributable 64-bit (Microsoft)]: https://aka.ms/vs/17/release/vc_redist.x64.exe
[Redistributable 32-bit (Microsoft)]: https://aka.ms/vs/17/release/vc_redist.x86.exe