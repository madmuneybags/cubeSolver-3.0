from app import connect_to_esp32, send_to_esp32

sock = connect_to_esp32()
if not sock:
    exit("Could not connect")

while True:
    moves = input("Moves: ").strip()
    if moves == "quit":
        break
    if not moves:
        continue
    response = send_to_esp32(sock, "SCAN", moves)
    print(response)

sock.close()
