import socket

DISCOVERY_PORT = 5001

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Allow broadcast
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

sock.settimeout(3)

message = b"DISCOVER_CUBESOLVER"

def find_address():
    sock.sendto(
        message,
        ("255.255.255.255", DISCOVERY_PORT)
    )

    try:
        data, addr = sock.recvfrom(1024)

        print("Found ESP32:")
        print(data.decode())
        print("IP:", addr[0])
        return addr[0]

    except socket.timeout:
        print("No ESP32 found")

if __name__ == "__main__":
    find_address()