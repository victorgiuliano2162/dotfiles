#!/usr/bin/env python3
import glob
import json
import os
import time


def find_cpu_temp_path():
    for path in glob.glob("/sys/class/hwmon/hwmon*/name"):
        try:
            with open(path, "r") as f:
                name = f.read().strip()
            if name in ("coretemp", "k10temp", "zenpower"):
                hwmon_dir = os.path.dirname(path)
                temp1 = os.path.join(hwmon_dir, "temp1_input")
                if os.path.exists(temp1):
                    return temp1
        except OSError:
            continue
    return None


def get_cpu_temp(temp_path):
    if not temp_path:
        return None
    try:
        with open(temp_path, "r") as f:
            return int(f.read().strip()) // 1000
    except (OSError, ValueError):
        return None


def get_avg_freq_ghz():
    freqs = []
    for path in glob.glob("/sys/devices/system/cpu/cpu[0-9]*/cpufreq/scaling_cur_freq"):
        try:
            with open(path, "r") as f:
                freqs.append(int(f.read().strip()))
        except (OSError, ValueError):
            continue
    if not freqs:
        return 0.0
    return (sum(freqs) / len(freqs)) / 1_000_000.0


def read_proc_stat():
    stats = {}
    with open("/proc/stat", "r") as f:
        for line in f:
            if not line.startswith("cpu"):
                break
            parts = line.split()
            name = parts[0]
            values = [int(x) for x in parts[1:]]
            idle = values[3] + (values[4] if len(values) > 4 else 0)
            total = sum(values)
            stats[name] = (idle, total)
    return stats


def calc_usage(prev, curr):
    usages = {}
    for name, (curr_idle, curr_total) in curr.items():
        if name not in prev:
            continue
        prev_idle, prev_total = prev[name]
        diff_total = curr_total - prev_total
        diff_idle = curr_idle - prev_idle
        if diff_total > 0:
            usages[name] = 100.0 * (diff_total - diff_idle) / diff_total
        else:
            usages[name] = 0.0
    return usages


def main():
    temp_path = find_cpu_temp_path()
    prev_stat = read_proc_stat()
    time.sleep(0.5)

    while True:
        curr_stat = read_proc_stat()
        usages = calc_usage(prev_stat, curr_stat)
        prev_stat = curr_stat

        total_usage = usages.get("cpu", 0.0)
        avg_freq = get_avg_freq_ghz()
        temp = get_cpu_temp(temp_path)

        tooltip_lines = []
        if temp is not None:
            tooltip_lines.append(f"Temperatura: {temp}°C")
        tooltip_lines.append(f"Uso total: {total_usage:.0f}%")

        core_names = sorted(
            [k for k in usages if k != "cpu"],
            key=lambda x: int(x[3:]),
        )
        for core in core_names:
            tooltip_lines.append(f"Core {core[3:]}: {usages[core]:.0f}%")

        css_class = ""
        if total_usage >= 90:
            css_class = "critical"
        elif total_usage >= 70:
            css_class = "warning"

        output = {
            "text": f"CPU {avg_freq:.2f}GHz",
            "tooltip": "\n".join(tooltip_lines),
            "class": css_class,
        }
        print(json.dumps(output), flush=True)
        time.sleep(2)


if __name__ == "__main__":
    main()
