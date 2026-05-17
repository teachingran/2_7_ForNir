import socket

from business_logic import BusinessLogic
from communication import Communication

   
QUEUE_SIZE = 1

class TcpServer:

    def __init__(self, ip, port):
        self.ip = ip
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
    def start(self):
        
        try:
            self.server_socket.bind((self.ip, self.port))
            self.server_socket.listen(QUEUE_SIZE)
            print(f"Server is listening on {self.ip}:{self.port}")

            while True:
                client_socket, client_address = self.server_socket.accept()
                print(f"Client connected: {client_address}")
                self.handle_client(client_socket)

        except socket.error as err:
            print("Failed to open server socket - " + str(err))
        finally:
            if self.server_socket is not None:
                self.server_socket.close()

    def handle_client(self, client_socket):
        try:
            while True:
            
                message = Communication.receive_message(client_socket)
                if message is None:
                    return

                msg_type, command_line = message
                print("Command received:", command_line)
                if command_line.upper() == "EXIT":
                    break

                response = BusinessLogic.handle_command(command_line)
                print (f"response: {response}")
                    
                if response.get("res_type") == BusinessLogic.BINARY_FILE:   
                    Communication.send_file(client_socket, response["data"])
                else:
                    Communication.send_message(client_socket, response["data"])

        except (socket.error, ValueError) as err:
            print("Client communication error - " + str(err))
        finally:
            client_socket.close()
            print("Client socket closed")


def main() -> None:
    IP = "0.0.0.0"
    PORT = 20003
    server = TcpServer(IP, PORT)
    server.start()


if __name__ == "__main__":
    main()
