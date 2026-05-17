"""
client.py
Technician side.
The client sends commands to the server and prints the response.
"""

import socket
from typing import Any

from communication import Communication


class TcpClient:

    def __init__(self, server_ip, server_port):
        self.server_ip = server_ip
        self.server_port = server_port
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def connect(self):
        self.client_socket.connect((self.server_ip, self.server_port))

    def close(self):
        self.client_socket.close()
        self.client_socket = None

    def send_command(self, command_line):
        Communication.send_message(self.client_socket, command_line)
        
        message = Communication.receive_message(self.client_socket)

        if message is None:
            print("Server disconnected")
        else:
            msg_type, data = message

            if msg_type == Communication.TYPE_FILE:
                with open("received_screen.jpg", "wb") as file:
                    file.write(data)

                return "File saved as received_screen.jpg"
            else:
                return data

    def print_menu(self):
        supported_commands = [
            "DIR <folder_path>",
            "DELETE <file_path>",
            "COPY <source_file_path> <destination_file_path>",
            "EXECUTE <full_exe_path>",
            "SCREENSHOT_TAKE",
            "PHOTO_SEND",
            "EXIT",
        ]
        print("\nSupported commands:")
        for command in supported_commands:
            print("  " + command)
        print()

    def print_response(self, response):
        items = response.split(",")
        for item in items:
            print("  " + str(item))

    def run(self):
        try:
            self.connect()
            self.print_menu()

            while True:
                command_line = input("Enter command: ")
#                if not command_line:
#                    continue
                if command_line.upper() == "EXIT":
                    break
                response = self.send_command(command_line)
                self.print_response(response)


        except socket.error as err:
            print("Error in communication with server - " + str(err))
        finally:
            self.close()


def main() -> None:
    server_ip = "127.0.0.1"
    server_port = 20003
    client = TcpClient(server_ip, server_port)
    client.run()


if __name__ == "__main__":
    main()
