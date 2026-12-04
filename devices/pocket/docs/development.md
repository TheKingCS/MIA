# MIA Pocket: development

## The toolchain on Windows (set up 2026-12-03 on Zac's PC)

devkitPro's 3DS toolchain through MSYS2 (devkitPro's own pacman packages):

1. `winget install --id MSYS2.MSYS2 -e` (installs to `C:\msys64`).
2. In `C:\msys64\usr\bin\bash`, trust devkitPro's signing key (Dave Murphy, "WinterMute", devkitPro's maintainer):
   `pacman-key --recv-keys BC26F752D25B92CE272E0F44F7FD5492264BB9D0 --keyserver keyserver.ubuntu.com` then
   `pacman-key --lsign-key BC26F752D25B92CE272E0F44F7FD5492264BB9D0`.
3. Add to `C:\msys64\etc\pacman.conf`:
   ```
   [dkp-libs]
   Server = https://pkg.devkitpro.org/packages

   [dkp-windows]
   Server = https://pkg.devkitpro.org/packages/windows/$arch/
   ```
4. `pacman -U https://pkg.devkitpro.org/devkitpro-keyring.pkg.tar.zst`, then `pacman -Sy`, then
   `pacman -S --needed 3ds-dev make`. The toolchain lands in `C:\msys64\opt\devkitpro`.

(pkg.devkitpro.org answers only pacman itself: a browser or curl gets 403.)

## Building

From `devices/pocket/firmware`, in MSYS2's bash:

```
source /etc/profile.d/devkit-env.sh
export TMP=/tmp TEMP=/tmp PATH=/opt/devkitpro/devkitARM/bin:/opt/devkitpro/tools/bin:$PATH
make
```

That makes `mia-pocket.3dsx` (and `.smdh`, its icon and title). `make clean` removes the build. The build output
is git-ignored.

## Running it

- **In an emulator (Simulated):** Azahar, the Citra successor (`winget install --id AzaharEmu.Azahar -e`; it asks
  Windows for permission, so Zac runs it). File > Load File > `mia-pocket.3dsx`.
- **On the console (Tested on hardware):** the 3DS needs custom firmware first: Luma3DS by the guide at
  https://3ds.hacks.guide/ for its firmware version (Zac does this, on the console; nothing here touches it). Then
  copy `mia-pocket.3dsx` to the SD card's `/3ds/` folder and open it from the Homebrew Launcher. With the console
  on the same Wi-Fi, `3dslink mia-pocket.3dsx -a <3DS IP>` sends a new build without moving the SD card
  (in the Homebrew Launcher, press Y to wait for it).

## Code layout

- `src/main.c`: services, the frame loop, START to quit.
- `src/app.h`: the app's state (module, link state, battery, Wi-Fi) and the screens' functions.
- `src/screens.c`: the top screen (status, companion, the module's view) and the bottom (controls, the tab bar).
- `src/theme.h`, `src/theme.c`: the Aquatic glass look and drawing helpers.

- `src/companion.h`, `src/companion.c`: MIA herself, the robot cat from Zac's concept (DEC-0303), drawn in code.

Phase 2 adds `src/net.c` (HTTP over `soc:U`), `src/json.c` (jsmn) and `src/store.c` (the device key and settings
on the SD card, `sdmc:/3ds/mia-pocket/`).
