def level_meter(value):
    filled = int(value / 6)
    return "█" * filled + "░" * (21 - filled)


def drum_channel_row(key, label, enabled, right):
    key_spacing = " " * (6 - len(key))
    status = "\033[92mON\033[0m" if enabled else "\033[90m·\033[0m"
    status_cell = f"[{status}]" + ("" if enabled else " ")
    return f"  [{key}]{key_spacing}{label + ':':<18}{status_cell}     |   {right}"
