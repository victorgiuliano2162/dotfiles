#!/usr/bin/python3
import os
import subprocess
import sys

PROFILES = [
    ("power-saver", "  Economia de energia", "Modo Economia de energia ativado"),
    ("balanced", "  Equilibrado", "Modo Equilibrado ativado"),
    ("performance", "  Desempenho", "Modo Desempenho ativado"),
]

MENU_PATH = os.path.expanduser("~/.config/waybar/power_profiles_menu.xml")


def write_menu(active_profile: str) -> None:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<interface>",
        '  <object class="GtkMenu" id="menu">',
    ]
    for profile_id, label, _ in PROFILES:
        display = f"{label}  ●" if profile_id == active_profile else label
        lines.extend([
            "    <child>",
            f'      <object class="GtkMenuItem" id="{profile_id}">',
            f'        <property name="label">{display}</property>',
            "      </object>",
            "    </child>",
        ])
    lines.extend(["  </object>", "</interface>", ""])
    with open(MENU_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in {p[0] for p in PROFILES}:
        print("Uso: set-power-profile.py <power-saver|balanced|performance>", file=sys.stderr)
        return 1

    target = sys.argv[1]
    subprocess.run(
        ["/usr/bin/python3", "/usr/bin/powerprofilesctl", "set", target],
        check=True,
    )

    write_menu(target)

    msg = next(m for pid, _, m in PROFILES if pid == target)
    subprocess.run(
        ["notify-send", "-a", "Energia", "-u", "low", "Plano de energia", msg],
        check=False,
    )
    subprocess.run(["pkill", "-SIGUSR2", "-x", "waybar"], check=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
