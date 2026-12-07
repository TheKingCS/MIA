// os/poc/desktop/probe.qml: D0's check that a Plasma widget's QML can call the session D-Bus (the orb widget's link
// to MIA, docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md D2). Run offscreen by spike.sh; prints "PROBE qml-dbus ok" and
// the bus's names when the call answers, else what failed.
import QtQuick
import org.kde.plasma.workspace.dbus as DBus

Item {
    Component.onCompleted: {
        try {
            const reply = DBus.SessionBus.asyncCall({
                "service": "org.freedesktop.DBus", "path": "/org/freedesktop/DBus",
                "iface": "org.freedesktop.DBus", "member": "ListNames", "arguments": []
            });
            reply.finished.connect(() => {
                if (reply.isError) {
                    console.log("PROBE qml-dbus error " + reply.error);
                } else {
                    console.log("PROBE qml-dbus ok " + JSON.stringify(reply.value));
                }
                Qt.quit();
            });
        } catch (e) {
            console.log("PROBE qml-dbus threw " + e + " keys=" + Object.keys(DBus.SessionBus || {}));
            Qt.quit();
        }
    }
}
