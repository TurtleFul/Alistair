#!/usr/bin/env python3
"""SDDM Qt6 / Plasma 6 Login Theme Emitter (`dist/sddm/themes/alistair-{graphite,moss}/`).

Generates clean, dependency-light Qt6 QML SDDM login themes directly from `tokens/tokens.json`:
  - Uses standard `QtQuick` + `QtQuick.Controls` + `SddmComponents 2.0` (zero fragile private imports)
  - Displays the flavor's matte geometric wallpaper + Horns & Hex Ring emblem
  - Matte 6px login card with 1px outer hairline, user selector, password field, session picker
  - Sleep / Restart (wheat) / Shut Down (coral) power actions with matching color hover pills
  - Generates `preview.png` for System Settings -> Login Screen (SDDM) and KDE Store
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from emit_global_theme import _hex_rgb, _render_matte_backdrop


def _render_sddm_preview(flavor: dict[str, Any]) -> bytes:
    """Render an 800x500 SDDM login screen preview card matching Main.qml."""
    c = flavor["colors"]
    s = c["surface"]
    t = c["text"]
    a = c["accent"]
    b = c["border"]
    sem = c["semantic"]

    canvas = _render_matte_backdrop(800, 500, flavor, scale_down=2)

    win_bg = _hex_rgb(s["window"])
    view_bg = _hex_rgb(s["view"])
    elev_bg = _hex_rgb(s["elevated"])
    panel_bg = _hex_rgb(s["panel"])
    border_col = _hex_rgb(b["outer"])
    border_sub = _hex_rgb(b["subtle"])
    text_pri = _hex_rgb(t["primary"])
    text_sec = _hex_rgb(t["secondary"])
    acc_pri = _hex_rgb(a["primary"])
    acc_solid = _hex_rgb(a["solid"])
    wheat = _hex_rgb(sem["neutral"])
    neg = _hex_rgb(sem["negative"])

    # Clock + date at top-center
    canvas.fill_rect(352, 54, 96, 16, text_pri, 0.92, radius=4)
    canvas.fill_rect(368, 78, 64, 6, text_sec, 0.65, radius=3)

    # Centered matte login card
    cx, cy, cw, ch = 260, 122, 280, 266
    canvas.fill_rect(cx, cy, cw, ch, win_bg, 0.96, radius=6)
    canvas.stroke_rect(cx, cy, cw, ch, border_col, 1.0)

    # Mini Horns & Hex Ring badge
    ox, oy, sc = 376.0, 142.0, 1.0
    def pt(vx: float, vy: float) -> tuple[float, float]:
        return ox + vx * sc, oy + vy * sc
    canvas.draw_line(*pt(11, 8), *pt(17, 24), acc_pri, 3.0, 1.0)
    canvas.draw_line(*pt(37, 8), *pt(31, 24), acc_pri, 3.0, 1.0)
    canvas.draw_line(*pt(17, 23), *pt(31, 23), acc_pri, 3.5, 1.0)
    canvas.fill_rect(394, 166, 12, 6, acc_pri, 0.85, radius=2)
    canvas.stroke_rect(395, 174, 10, 8, wheat, 1.0)

    # Username bar
    canvas.fill_rect(356, 202, 88, 7, text_pri, 0.90, radius=3)

    # Password field (with focus ring)
    canvas.fill_rect(cx + 28, cy + 110, cw - 56, 34, view_bg, 1.0, radius=4)
    canvas.stroke_rect(cx + 28, cy + 110, cw - 56, 34, acc_pri, 0.95)
    for dot_i in range(6):
        canvas.fill_rect(cx + 42 + dot_i * 12, cy + 124, 6, 6, text_pri, 0.85, radius=3)

    # Primary Sign In button
    canvas.fill_rect(cx + 28, cy + 158, cw - 56, 34, acc_solid, 1.0, radius=4)
    canvas.fill_rect(cx + 112, cy + 172, 56, 6, text_pri, 0.95, radius=3)

    # Session & helper row inside card footer
    canvas.fill_rect(cx + 28, cy + 216, 94, 24, elev_bg, 1.0, radius=4)
    canvas.stroke_rect(cx + 28, cy + 216, 94, 24, border_sub, 1.0)
    canvas.fill_rect(cx + 40, cy + 226, 56, 4, text_sec, 0.75, radius=2)

    # Bottom bar with Sleep / Restart (wheat) / Shut Down (coral)
    canvas.fill_rect(0, 464, 800, 36, panel_bg, 0.94)
    canvas.fill_rect(0, 464, 800, 1, border_sub, 1.0)
    canvas.fill_rect(18, 479, 86, 5, text_sec, 0.70, radius=2)
    # Power action pills on bottom right
    canvas.fill_rect(574, 473, 56, 18, elev_bg, 0.70, radius=4)
    canvas.fill_rect(586, 480, 32, 4, text_sec, 0.85, radius=2)
    canvas.fill_rect(640, 473, 62, 18, _hex_rgb(sem["neutralBg"]), 0.90, radius=4)
    canvas.fill_rect(652, 480, 38, 4, wheat, 0.95, radius=2)
    canvas.fill_rect(712, 473, 70, 18, _hex_rgb(sem["negativeBg"]), 0.90, radius=4)
    canvas.fill_rect(724, 480, 46, 4, neg, 0.95, radius=2)

    return canvas.to_png()


def _sddm_main_qml(flavor: dict[str, Any]) -> str:
    c = flavor["colors"]
    s = c["surface"]
    t = c["text"]
    a = c["accent"]
    b = c["border"]
    sem = c["semantic"]

    return f"""/*
    SPDX-License-Identifier: GPL-3.0-or-later
    {flavor['name']} — SDDM Qt6 / Plasma 6 Login Theme
    Auto-generated from tokens/tokens.json
*/

import QtQuick
import QtQuick.Controls
import SddmComponents 2.0

Rectangle {{
    id: root
    width: 1920
    height: 1080
    color: "{s['panel']}"

    property int currentUserIndex: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
    property int currentSessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property string errorMessage: ""

    function currentUserName() {{
        if (userModel.count <= 0) return "";
        return userModel.data(userModel.index(currentUserIndex, 0), Qt.UserRole + 1) || userModel.lastUser || "";
    }}

    function currentDisplayName() {{
        if (userModel.count <= 0) return "";
        return userModel.data(userModel.index(currentUserIndex, 0), Qt.UserRole + 2) || currentUserName();
    }}

    function currentSessionName() {{
        if (sessionModel.count <= 0) return "Plasma";
        return sessionModel.data(sessionModel.index(currentSessionIndex, 0), Qt.UserRole + 4) || "Plasma";
    }}

    function triggerLogin() {{
        errorMessage = "";
        sddm.login(currentUserName(), passwordField.text, currentSessionIndex);
    }}

    Connections {{
        target: sddm
        function onLoginFailed() {{
            errorMessage = "Authentication failed — please try again.";
            passwordField.text = "";
            passwordField.forceActiveFocus();
        }}
        function onLoginSucceeded() {{
            errorMessage = "";
        }}
    }}

    // Matte geometric Alistair wallpaper
    Image {{
        anchors.fill: parent
        source: config.background || "assets/background.png"
        fillMode: Image.PreserveAspectCrop
        smooth: true
    }}

    // Subtle live clock & date
    Column {{
        id: clockBlock
        anchors.top: parent.top
        anchors.topMargin: Math.max(48, parent.height * 0.10)
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 6

        Text {{
            id: timeLabel
            anchors.horizontalCenter: parent.horizontalCenter
            color: "{t['primary']}"
            font.family: "Noto Sans"
            font.pixelSize: 54
            font.weight: Font.Medium
            text: Qt.formatTime(new Date(), "HH:mm")
        }}

        Text {{
            id: dateLabel
            anchors.horizontalCenter: parent.horizontalCenter
            color: "{t['secondary']}"
            font.family: "Noto Sans"
            font.pixelSize: 15
            text: Qt.formatDate(new Date(), "dddd, d MMMM yyyy")
        }}

        Timer {{
            interval: 15000
            running: true
            repeat: true
            onTriggered: {{
                var now = new Date();
                timeLabel.text = Qt.formatTime(now, "HH:mm");
                dateLabel.text = Qt.formatDate(now, "dddd, d MMMM yyyy");
            }}
        }}
    }}

    // Centered matte login card
    Rectangle {{
        id: loginCard
        width: 360
        implicitHeight: cardCol.implicitHeight + 56
        anchors.centerIn: parent
        anchors.verticalCenterOffset: 24
        radius: 6
        color: "{s['window']}"
        border.width: 1
        border.color: "{b['outer']}"

        Column {{
            id: cardCol
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 28
            spacing: 16

            // Brand emblem (Horns & Hex Ring)
            Image {{
                width: 64
                height: 64
                anchors.horizontalCenter: parent.horizontalCenter
                source: "assets/logo.svg"
                sourceSize.width: 128
                sourceSize.height: 128
                smooth: true
            }}

            // User selector row
            Row {{
                anchors.horizontalCenter: parent.horizontalCenter
                spacing: 10

                Rectangle {{
                    visible: userModel.count > 1
                    width: 26
                    height: 26
                    radius: 4
                    color: prevUserMa.containsMouse ? "{s['hover']}" : "{s['elevated']}"
                    border.width: 1
                    border.color: "{b['subtle']}"
                    Text {{
                        anchors.centerIn: parent
                        text: "‹"
                        color: "{t['primary']}"
                        font.pixelSize: 16
                    }}
                    MouseArea {{
                        id: prevUserMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: currentUserIndex = (currentUserIndex - 1 + userModel.count) % userModel.count
                    }}
                }}

                Text {{
                    anchors.verticalCenter: parent.verticalCenter
                    text: currentDisplayName()
                    color: "{t['primary']}"
                    font.family: "Noto Sans"
                    font.pixelSize: 16
                    font.weight: Font.DemiBold
                }}

                Rectangle {{
                    visible: userModel.count > 1
                    width: 26
                    height: 26
                    radius: 4
                    color: nextUserMa.containsMouse ? "{s['hover']}" : "{s['elevated']}"
                    border.width: 1
                    border.color: "{b['subtle']}"
                    Text {{
                        anchors.centerIn: parent
                        text: "›"
                        color: "{t['primary']}"
                        font.pixelSize: 16
                    }}
                    MouseArea {{
                        id: nextUserMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: currentUserIndex = (currentUserIndex + 1) % userModel.count
                    }}
                }}
            }}

            // Password field
            Rectangle {{
                width: parent.width
                height: 38
                radius: 4
                color: "{s['view']}"
                border.width: 1
                border.color: passwordField.activeFocus ? "{a['primary']}" : "{b['outer']}"

                TextInput {{
                    id: passwordField
                    anchors.fill: parent
                    anchors.leftMargin: 12
                    anchors.rightMargin: 12
                    verticalAlignment: TextInput.AlignVCenter
                    echoMode: TextInput.Password
                    color: "{t['primary']}"
                    selectionColor: "{a['solid']}"
                    selectedTextColor: "{t['onAccent']}"
                    font.family: "Noto Sans"
                    font.pixelSize: 13
                    focus: true
                    Keys.onReturnPressed: triggerLogin()
                    Keys.onEnterPressed: triggerLogin()

                    Text {{
                        anchors.fill: parent
                        verticalAlignment: Text.AlignVCenter
                        text: "Password"
                        color: "{t['disabled']}"
                        font.family: "Noto Sans"
                        font.pixelSize: 13
                        visible: passwordField.text.length === 0
                    }}
                }}
            }}

            // Inline error badge
            Rectangle {{
                visible: root.errorMessage.length > 0
                width: parent.width
                height: 30
                radius: 4
                color: "{sem['negativeBg']}"
                border.width: 1
                border.color: "{sem['negative']}"

                Text {{
                    anchors.centerIn: parent
                    text: root.errorMessage
                    color: "{sem['negative']}"
                    font.family: "Noto Sans"
                    font.pixelSize: 12
                }}
            }}

            // Sign In button
            Rectangle {{
                width: parent.width
                height: 38
                radius: 4
                color: loginMa.pressed ? "{a['surface']}" : (loginMa.containsMouse ? "{a['border']}" : "{a['solid']}")

                Text {{
                    anchors.centerIn: parent
                    text: "Sign In"
                    color: "{t['onAccent']}"
                    font.family: "Noto Sans"
                    font.pixelSize: 13
                    font.weight: Font.Medium
                }}

                MouseArea {{
                    id: loginMa
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: triggerLogin()
                }}
            }}
        }}
    }}

    // Bottom docked matte bar (Session switcher + Sleep / Restart / Shut Down)
    Rectangle {{
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        height: 44
        color: "{s['panel']}"

        Rectangle {{
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            height: 1
            color: "{b['subtle']}"
        }}

        // Session cycle button (bottom left)
        Rectangle {{
            anchors.left: parent.left
            anchors.leftMargin: 16
            anchors.verticalCenter: parent.verticalCenter
            height: 28
            width: sessionLbl.implicitWidth + 24
            radius: 4
            color: sessionMa.containsMouse ? "{s['elevated']}" : "transparent"
            border.width: sessionMa.containsMouse ? 1 : 0
            border.color: "{b['subtle']}"

            Text {{
                id: sessionLbl
                anchors.centerIn: parent
                text: "Session: " + currentSessionName()
                color: "{t['secondary']}"
                font.family: "Noto Sans"
                font.pixelSize: 12
            }}

            MouseArea {{
                id: sessionMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: {{
                    if (sessionModel.count > 0) {{
                        currentSessionIndex = (currentSessionIndex + 1) % sessionModel.count;
                    }}
                }}
            }}
        }}

        // Power controls with colored hover highlights (bottom right)
        Row {{
            anchors.right: parent.right
            anchors.rightMargin: 16
            anchors.verticalCenter: parent.verticalCenter
            spacing: 8

            // Sleep
            Rectangle {{
                visible: sddm.canSuspend
                height: 28
                width: sleepTxt.implicitWidth + 22
                radius: 4
                color: sleepMa.containsMouse ? "{s['elevated']}" : "transparent"
                border.width: sleepMa.containsMouse ? 1 : 0
                border.color: "{b['outer']}"
                Text {{
                    id: sleepTxt
                    anchors.centerIn: parent
                    text: "Sleep"
                    color: sleepMa.containsMouse ? "{t['primary']}" : "{t['secondary']}"
                    font.family: "Noto Sans"
                    font.pixelSize: 12
                    font.weight: Font.Medium
                }}
                MouseArea {{
                    id: sleepMa
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: sddm.suspend()
                }}
            }}

            // Restart (warm wheat hover highlight)
            Rectangle {{
                visible: sddm.canReboot
                height: 28
                width: rebootTxt.implicitWidth + 22
                radius: 4
                color: rebootMa.containsMouse ? "{sem['neutralBg']}" : "transparent"
                border.width: rebootMa.containsMouse ? 1 : 0
                border.color: "{sem['neutral']}"
                Text {{
                    id: rebootTxt
                    anchors.centerIn: parent
                    text: "Restart"
                    color: "{sem['neutral']}"
                    font.family: "Noto Sans"
                    font.pixelSize: 12
                    font.weight: Font.Medium
                }}
                MouseArea {{
                    id: rebootMa
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: sddm.reboot()
                }}
            }}

            // Shut Down (muted coral hover highlight)
            Rectangle {{
                visible: sddm.canPowerOff
                height: 28
                width: powerTxt.implicitWidth + 22
                radius: 4
                color: powerMa.containsMouse ? "{sem['negativeBg']}" : "transparent"
                border.width: powerMa.containsMouse ? 1 : 0
                border.color: "{sem['negative']}"
                Text {{
                    id: powerTxt
                    anchors.centerIn: parent
                    text: "Shut Down"
                    color: "{sem['negative']}"
                    font.family: "Noto Sans"
                    font.pixelSize: 12
                    font.weight: Font.Medium
                }}
                MouseArea {{
                    id: powerMa
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: sddm.powerOff()
                }}
            }}
        }}
    }}

    Component.onCompleted: passwordField.forceActiveFocus()
}}
"""


def emit_sddm_themes(tokens: dict[str, Any], dist_dir: Path, root_dir: Path) -> list[Path]:
    """Emit Qt6/Plasma 6 SDDM login themes for Graphite and Moss."""
    meta = tokens["meta"]
    written: list[Path] = []

    for key, flavor in tokens["flavors"].items():
        kebab_id = flavor["kebabId"]
        flavor_id = flavor["id"]
        sddm_dir = dist_dir / "sddm" / "themes" / kebab_id
        assets_dir = sddm_dir / "assets"
        assets_dir.mkdir(parents=True, exist_ok=True)

        # Copy flavor's generated wallpaper & logo into SDDM theme assets (100% self-contained!)
        wp_src = dist_dir / "wallpapers" / flavor_id / "contents" / "images" / "1920x1080.png"
        bg_dst = assets_dir / "background.png"
        if wp_src.exists():
            shutil.copy2(wp_src, bg_dst)
            written.append(bg_dst)

        logo_src = root_dir / "src" / "logo" / ("alistair-logo-moss.svg" if key == "moss" else "alistair-logo.svg")
        logo_dst = assets_dir / "logo.svg"
        if logo_src.exists():
            shutil.copy2(logo_src, logo_dst)
            written.append(logo_dst)

        metadata_desktop = "\n".join(
            [
                "[SddmGreeterTheme]",
                f"Name={flavor['name']}",
                f"Description={flavor['tagline']} — Qt6/Plasma 6 SDDM login theme",
                f"Author={meta['author']}",
                f"License={meta['license']}",
                "Type=sddm-theme",
                f"Version={meta['version']}",
                "Website=https://github.com/TurtleFul/Alistair",
                "Screenshot=preview.png",
                "MainScript=Main.qml",
                "ConfigFile=theme.conf",
                f"Theme-Id={kebab_id}",
                "Theme-API=2.0",
                "QtVersion=6",
                "",
            ]
        )
        meta_path = sddm_dir / "metadata.desktop"
        meta_path.write_text(metadata_desktop, encoding="utf-8")
        written.append(meta_path)

        theme_conf = "\n".join(
            [
                "[General]",
                "background=assets/background.png",
                "type=image",
                f"color={flavor['colors']['surface']['panel']}",
                "fontSize=11",
                "",
            ]
        )
        conf_path = sddm_dir / "theme.conf"
        conf_path.write_text(theme_conf, encoding="utf-8")
        written.append(conf_path)

        main_qml_path = sddm_dir / "Main.qml"
        main_qml_path.write_text(_sddm_main_qml(flavor), encoding="utf-8")
        written.append(main_qml_path)

        preview_path = sddm_dir / "preview.png"
        preview_path.write_bytes(_render_sddm_preview(flavor))
        written.append(preview_path)

    return written
