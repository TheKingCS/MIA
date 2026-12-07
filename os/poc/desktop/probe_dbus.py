"""
os/poc/desktop/probe_dbus.py
==============================

D0's check that MIA's desktop companion can offer a session D-Bus service with PySide6's own QtDBus (the plan's D2:
`org.mia.Desktop`, called by the orb widget, the start menu's search and the desktop entries). It registers the name
and one object with a `Ping` method, asks the bus to call it from outside (gdbus, as another program would), and
prints "D0 pyside-dbus-service: yes" when the answer comes back, else what failed. Run by spike.sh on a session bus.
"""

import sys

try:
    from PySide6.QtCore import ClassInfo, QCoreApplication, QObject, QProcess, QTimer, Slot
    from PySide6.QtDBus import QDBusConnection
except ImportError as problem:  # the package isn't there: the finding
    print(f"D0 pyside-dbus-service: no (PySide6 QtDBus not importable: {problem})")
    sys.exit(0)


@ClassInfo({"D-Bus Interface": "org.mia.Desktop"})
class Desktop(QObject):
    """The probe's stand-in for the companion's D-Bus object."""

    @Slot(result=str)
    def Ping(self) -> str:  # noqa: N802 - D-Bus method names are CamelCase
        """Answers, so a caller knows the service is there."""
        return "pong from MIA"


def main() -> int:
    """Registers the service, calls it from another process, prints the result."""
    app = QCoreApplication(sys.argv)
    bus = QDBusConnection.sessionBus()
    if not bus.isConnected():
        print("D0 pyside-dbus-service: no (no session bus)")
        return 0
    desktop = Desktop()
    ok_name = bus.registerService("org.mia.Desktop")
    ok_object = bus.registerObject("/org/mia/Desktop", desktop, QDBusConnection.ExportAllSlots)
    caller = QProcess()

    def call() -> None:
        """Asks gdbus, a separate program, to call Ping while this event loop serves it."""
        caller.start("gdbus", ["call", "--session", "--dest", "org.mia.Desktop", "--object-path", "/org/mia/Desktop",
                               "--method", "org.mia.Desktop.Ping"])

    def done() -> None:
        """Reads gdbus's answer and ends the probe."""
        out = bytes(caller.readAllStandardOutput()).decode().strip()
        err = bytes(caller.readAllStandardError()).decode().strip()
        found = "pong from MIA" in out
        print(f"D0 pyside-dbus-service: {'yes' if found else 'no'} (name {ok_name}, object {ok_object}; "
              f"answer {out or err})")
        app.quit()

    caller.finished.connect(lambda *_: done())
    QTimer.singleShot(200, call)
    QTimer.singleShot(20000, app.quit)
    app.exec()
    return 0


if __name__ == "__main__":
    sys.exit(main())
