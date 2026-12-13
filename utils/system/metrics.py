# This file is part of owo-dusk.
#
# Copyright (c) 2024-present EchoQuill
#
# Portions of this file are based on code by EchoQuill, licensed under the
# GNU General Public License v3.0 (GPL-3.0).
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

import psutil

process = psutil.Process()

# cpu_percent returns `0.0` when first called
# this is to prevent that
try:
    psutil.cpu_percent()
except PermissionError:
    pass
process.cpu_percent()


def get_cpu_details():
    cpu_cores = psutil.cpu_count() or 1

    try:
        system_cpu = psutil.cpu_percent()
        print(system_cpu)
    except PermissionError:
        # sometimes android can be slightly weird
        # a fallback incase of errors
        # however, considering Termux users install `python-psutil` maintained
        # by termux directory, we have hope!
        system_cpu = None

    # Normalized to 0-100 precent across available cores
    program_cpu = round(process.cpu_percent() / cpu_cores, 1)

    return {
        "cores": cpu_cores,
        "system_percent": system_cpu,
        "program_percent": program_cpu,
    }


def get_ram_details():
    vm = psutil.virtual_memory()
    program_mb = round(process.memory_info().rss / (1024 * 1024), 1)

    return {
        "system_used_mb": round(vm.used / (1024 * 1024), 1),
        "system_total_mb": round(vm.total / (1024 * 1024), 1),
        "system_percent": vm.percent,
        "program_used_mb": program_mb,
    }

def get_system_details():
    """
    Returns RAM and CPU details
    """

    return {
        "ram": get_ram_details(),
        "cpu": get_cpu_details()
    }