import ipaddress
import socket
from common_ports import ports_and_services


def get_open_ports(target, port_range, verbose=False):
    open_ports = []
    ip = None
    hostname = None

    try:
        ipaddress.ip_address(target)
        ip = target
        try:
            resolved_host = socket.gethostbyaddr(target)[0]
            if resolved_host and resolved_host != target:
                hostname = resolved_host
        except socket.herror:
            try:
                resolved_name = socket.getnameinfo((target, 0), 0)[0]
                if resolved_name and resolved_name != target:
                    hostname = resolved_name
            except socket.gaierror:
                hostname = None
    except ValueError:
        try:
            ip = socket.gethostbyname(target)
            hostname = target
        except socket.gaierror:
            parts = target.split(".")
            if len(parts) == 4 and all(p.isdigit() for p in parts):
                return "Error: Invalid IP address"
            return "Error: Invalid hostname"

    start_port, end_port = port_range
    for port in range(start_port, end_port + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(1.5)
            if sock.connect_ex((ip, port)) == 0:
                open_ports.append(port)

    if not verbose:
        return open_ports

    if hostname:
        header = f"Open ports for {hostname} ({ip})"
    else:
        header = f"Open ports for {ip}"

    lines = [header, "PORT     SERVICE"]
    for port in open_ports:
        service = ports_and_services.get(port, "")
        lines.append(f"{port:<9}{service}")

    return "\n".join(lines)