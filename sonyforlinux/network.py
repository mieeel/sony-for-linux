"""Waits for the camera's "Send to Computer" announcement."""
import ipaddress, re, socket, time, urllib.parse, urllib.request

from .config import config


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


# no proxy, no redirects: the camera is on the local network
http = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)


def is_sony(packet, ip):
    """True if the announcement comes from a Sony camera on the local network."""
    location = re.search(r"^LOCATION:\s*(\S+)", packet, re.I | re.M)
    if "MtpNullService" not in packet or not location:
        return False
    try:
        url = urllib.parse.urlsplit(location[1])
        if url.scheme != "http" or url.hostname != ip or url.username or not ipaddress.ip_address(ip).is_private:
            return False
        return b"Sony" in http.open(location[1], timeout=4).read(65536)
    except (OSError, ValueError):
        return False


def listen(on_camera):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("", 1900))
    group = socket.inet_aton("239.255.255.250") + socket.inet_aton("0.0.0.0")
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, group)
    done = 0
    while True:
        data, (ip, _) = sock.recvfrom(4096)
        # the camera repeats its announcement; ignore late ones after a session
        if "guid" in config and time.monotonic() - done > 30 and is_sony(data.decode(errors="ignore"), ip):
            on_camera(ip)
            done = time.monotonic()
