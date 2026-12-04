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
- `src/net.h`, `src/net.c`: plain HTTP/1.1 to MIA over `soc:U`, connecting without blocking (4 s), each wait bounded.
- `src/json.h`, `src/json.c`: a small reader for MIA's flat answers (no dependency).
- `src/store.h`, `src/store.c`: MIA's address and the device key, `sdmc:/3ds/mia-pocket/link.txt`.
- `src/link.h`, `src/link.c`: pairing, the status polls, chat, unpair, 401 and 410.
- `src/worker.h`, `src/worker.c`: the link's own thread; the frame loop sends requests and draws a copy taken each
  frame, so the screens and the companion never wait on the network.

## Linking it to MIA

1. On the PC, Settings > MIA Pocket: tick "Let MIA Pocket (the 3DS) reach MIA on the home network" (or tell MIA
   "turn on MIA Pocket" and approve the card). It shows the address to type, like `192.168.1.20:8766`. Windows may
   ask once whether Python may accept connections on private networks: allow it.
2. On the 3DS, Home > Set MIA's address (the number pad has `.` and `:`), then Pair with MIA. It shows a code.
3. Tell MIA "pair the device" and the code, and approve the card. The 3DS collects its key within 3 seconds.

## Testing the link without a 3DS

`tests/test_pocket_client_sim.py` builds `src/link.c`, `net.c`, `json.c` and `store.c` for the PC with
`firmware/host` (a stand-in for `<3ds.h>` and a driver, `link_sim.c`) and runs them against MIA's real server over
a socket. On Windows it uses MSYS2's own gcc (`pacman -S gcc` in MSYS2; MinGW's has no `poll()`); on Linux any gcc.
Windows' Smart App Control may refuse to run the just-built, unsigned test program (WinError 4551): the test then
skips and says so; it is never worked around. It passed on Zac's PC (2026-12-04) before the policy started
refusing it; on Linux it always runs.
