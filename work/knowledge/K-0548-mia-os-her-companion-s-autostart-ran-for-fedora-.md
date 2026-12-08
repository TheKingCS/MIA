---
id: K-0548
kind: debugging
title: MIA OS: her companion's autostart ran for Fedora's first-boot setup user and took her port
status: confirmed
by: claude
created: 2026-12-08T00:09:15+00:00
concerns: os/files/mia-companion, .github/workflows/mia-os-vm.yml
from: commit:124cbf7
---
XDG autostart (/etc/xdg/autostart/mia-companion.desktop) runs in every Plasma session, including the one Fedora's first-boot setup (plasma-setup) runs as its own system user. The companion enabled and started mia-runtime there, and that runtime held port 8765 (loopback ports are shared by all users), so the person's own runtime couldn't start her server or write her desktop session file, and her shell found nobody. Found in VM run 47911150914 from the runtime's journal ('Port 8765 is already in use') and a python process owned by plasma-setup. Fix: os/files/mia-companion exits for UIDs below 1000; the VM test fails if python runs as plasma-setup.
