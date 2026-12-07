"""
os/poc/desktop/probe_qml.py
=============================

Runs D0's probe.qml in PySide6's own QML engine, offscreen (the base image has no `qml` runner: the second run said
"no qml runtime"), adding Qt's system QML folder so Plasma's org.kde.plasma.workspace.dbus module is found. The QML
prints "PROBE qml-dbus ..." through console.log; this prints D0's line from it, and quits after 20 seconds if the
call never answers; on a failure, the engine's own warnings and how many roots loaded. Run by spike.sh on a session bus, as a person.
"""

import sys

try:
    from PySide6.QtCore import QTimer, QUrl, qInstallMessageHandler
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQml import QQmlApplicationEngine
except ImportError as missing:
    print(f"D0 qml-dbus-call: no (PySide6's QML not installed: {missing})")
    sys.exit(0)

seen = []


def _heard(_mode, _context, message) -> None:
    """Keeps every message the QML engine logs, for D0's line and for the reason when it fails."""
    seen.append(message)
    if "PROBE qml-dbus" in message:
        QGuiApplication.quit()


def main() -> None:
    """Loads probe.qml with the system QML folder on the import path and prints D0's line."""
    qInstallMessageHandler(_heard)
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()
    for folder in ("/usr/lib64/qt6/qml", "/usr/lib/qt6/qml"):
        engine.addImportPath(folder)
    engine.warnings.connect(lambda errors: seen.extend(f"engine: {e.toString()}" for e in errors))
    engine.load(QUrl.fromLocalFile("probe.qml"))
    seen.append(f"loaded roots: {len(engine.rootObjects())}; import paths: {engine.importPathList()[:4]}")
    QTimer.singleShot(20000, app.quit)
    app.exec()
    ok = [m for m in seen if "PROBE qml-dbus ok" in m]
    if ok:
        print(f"D0 qml-dbus-call: yes ({ok[0][:120]})")
    else:
        print("D0 qml-dbus-call: no")
        for line in seen[-8:]:
            print(f"  {line[:200]}")


if __name__ == "__main__":
    main()
