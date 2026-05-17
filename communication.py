class Communication:
    TYPE_TEXT = b"T"
    TYPE_FILE = b"F"
    SIZE_LEN = 8

    def send_message(sock, msg):
#        print(f"msg1: {msg}")
        msg = str(msg)
#        print(f"msg2: {msg}")
        encoded_msg = msg.encode("utf-8")

        size = str(len(encoded_msg)).zfill(Communication.SIZE_LEN).encode("ascii")
#        print(f"size: {size}")

        sock.sendall(Communication.TYPE_TEXT + size + encoded_msg)

    def send_file(sock, file_path):
#        print(f"send_file: {file_path}")
        with open(file_path, "rb") as file:
            data = file.read()
        
#        print(f"data: {data}")
        size = str(len(data)).zfill(Communication.SIZE_LEN).encode("ascii")
#        print(f"size: {size}")
        sock.sendall(Communication.TYPE_FILE + size + data)

    def _receive_exact(sock, size):
        data = b""

        while len(data) < size:
            chunk = sock.recv(size - len(data))

            if not chunk:
                return None

            data += chunk

        return data

    def receive_message(sock):
        # read msg type (1 byte: TYPE_TEXT = b"T", TYPE_FILE = b"F"
        msg_type = Communication._receive_exact(sock, 1)
#        print(f"msg_type: {msg_type}")

        if msg_type is None:
            return None
        # read data size (8 bytes)
        data_size = Communication._receive_exact(sock, Communication.SIZE_LEN)
#        print(f"data_size 1: {data_size}")
        data_size = int(data_size.decode("ascii"))
#        print(f"data_size 2: {data_size}")

        # read data (data_size bytes)
        data = Communication._receive_exact(sock, data_size)

        if msg_type == Communication.TYPE_FILE:
            return msg_type, data
        return msg_type, data.decode("utf-8")

