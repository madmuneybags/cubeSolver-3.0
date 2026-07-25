import socket
from discovery_test import find_address
HOST = find_address()   # ESP IP
PORT = 5000

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((HOST, PORT))

solution = "SOLVE:R U R' U' F2 L D2\n"
#solution = "SOLVE:L F R' L2 F2 U' L2 D' U2 F2 R' D2 F2 R' U2 B2 R B2 R2 U2 F'\n"
#solution = "DISP:\n"

#solution = "D' U' F' B' R' L'\n"

sock.sendall(solution.encode())
while(1):
    response = sock.recv(1024).decode().strip()
    print(response)    # Should print "OK"

sock.close()