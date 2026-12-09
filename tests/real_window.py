"""
tests.real_window
===================

A real Windows window for the Windows-only tests of her hands (core/win_windows.py, core/win_controls.py,
core/desktop_hands.py). The suite draws Qt off-screen (tests/conftest.py), where Windows can't see a window at all,
so the window is shown by a separate Python in Qt's normal Windows mode: run as a script it shows a window with the
title it's given, a "Customer name" field and a tall "Say hello" button, and prints one line per thing that happens
("shown", "clicked", "text <what's in the field>", "closed"). `RealWindow` starts it and reads those lines.
"""

import os
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class RealWindow:
    """The window in its own process: `wait_for(line)` until it says something, `close()` to end it."""

    def __init__(self, title: str) -> None:
        """Starts the window's process and a thread that reads what it says."""
        env = dict(os.environ, QT_QPA_PLATFORM="windows")
        self.process = subprocess.Popen([sys.executable, "-m", "tests.real_window", title], cwd=str(ROOT), env=env,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                        encoding="utf-8")
        self.lines: "queue.Queue[str]" = queue.Queue()
        self.said: list[str] = []
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self) -> None:
        """Puts each line the window prints on the queue."""
        for line in self.process.stdout:
            self.lines.put(line.rstrip("\n"))

    def wait_for(self, wanted: str, seconds: float = 20) -> bool:
        """Whether the window says `wanted` (a whole line) within `seconds`; everything it said is kept in `said`."""
        if wanted in self.said:
            return True
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            try:
                line = self.lines.get(timeout=max(0.05, deadline - time.monotonic()))
            except queue.Empty:
                break
            self.said.append(line)
            if line == wanted:
                return True
        return False

    def middle(self, name: str) -> tuple[int, int]:
        """Where the window said the middle of its "button" or "field" is, once it has said "shown"."""
        for line in self.said:
            word, *xy = line.split()
            if word == name and len(xy) == 2:
                return int(xy[0]), int(xy[1])
        raise AssertionError(f"the window never said where its {name} is: {self.said}")

    def close(self) -> str:
        """Ends the window's process if it's still running; what it wrote to stderr, for a failing test's message."""
        if self.process.poll() is None:
            self.process.kill()
        try:
            return self.process.communicate(timeout=10)[1] or ""
        except (subprocess.TimeoutExpired, ValueError):
            return ""


def main(title: str) -> None:
    """Shows the window and prints what happens to it, until it's closed (or two minutes pass)."""
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication, QLineEdit, QPushButton, QVBoxLayout, QWidget

    def say(line: str) -> None:
        """One line to the test, at once."""
        print(line, flush=True)

    class Window(QWidget):
        """The test window; says when it's closed."""

        def closeEvent(self, event) -> None:
            """Says "closed" and lets it close."""
            say("closed")
            super().closeEvent(event)

    app = QApplication([])
    app.setQuitOnLastWindowClosed(True)
    window = Window()
    window.setWindowTitle(title)
    layout = QVBoxLayout(window)
    field = QLineEdit()
    field.setAccessibleName("Customer name")
    button = QPushButton("Say hello")
    button.setMinimumHeight(80)
    field.textChanged.connect(lambda text: say(f"text {text}"))
    button.clicked.connect(lambda: say("clicked"))
    layout.addWidget(field)
    layout.addWidget(button)
    window.resize(500, 300)
    window.show()
    window.raise_()
    window.activateWindow()
    field.setFocus()

    def shown() -> None:
        """Says where the button's middle and the field's middle are on the screen, in real pixels, then "shown"."""
        ratio = window.devicePixelRatioF()
        for name, widget in (("button", button), ("field", field)):
            middle = widget.mapToGlobal(widget.rect().center())
            say(f"{name} {int(middle.x() * ratio)} {int(middle.y() * ratio)}")
        say("shown")

    QTimer.singleShot(500, shown)
    QTimer.singleShot(120_000, app.quit)
    app.exec()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "MIA test window")
