import glob
import os
import shlex
import shutil
import subprocess
import pyautogui
from pathlib import Path
from typing import Any

from communication import Communication

# static class - collection of common operations relative to my business
class BusinessLogic:
    SCREENSHOT_PATH = "screen.jpg"
    BINARY_FILE = "file"
    BINARY_TEXT = "text"

    # return either text or file
    def _success(data, res_type = BINARY_TEXT):
        return {
            "status": "OK",
            "data": data,
            "res_type": res_type
        }

    # failure -> return error msg as text
    def _error(error_msg):
        return {
            "status": "ERROR",
            "data": error_msg,
            "res_type": BusinessLogic.BINARY_TEXT
        }
        
    def _split_command(command_line):
        return command_line.split() # KISS...
        # Split command line supporting paths with spaces if they are quoted.
        # Example: COPY "C:\\program files\\...
        # return shlex.split(command_line, posix=False)
        

    def handle_command(command_line: str):
        try:
            print(f"command_line: {command_line}")
            parts = BusinessLogic._split_command(command_line)
        except ValueError as err:
            return BusinessLogic._error(f"Invalid command syntax: {err}")

#        print(f"parts: {parts}")
        command = parts[0].upper()
        args = parts[1:]

        try:
            if command == "DIR":
                return BusinessLogic.dir_command(args)
            if command == "DELETE":
                return BusinessLogic.delete_command(args)
            if command == "COPY":
                return BusinessLogic.copy_command(args)
            if command == "EXECUTE":
                return BusinessLogic.execute_command(args)
            if command == "SCREENSHOT_TAKE":
                return BusinessLogic.screenshot_take_command(args)
            if command == "PHOTO_SEND":
                return BusinessLogic.photo_send_command(args)
            if command == "EXIT":
                return BusinessLogic._success("Connection closed")

            return BusinessLogic._error("Unknown command")
        except Exception as err:
            return BusinessLogic._error(str(err))

    @staticmethod
    def dir_command(args):
        if len(args) != 1:
            return BusinessLogic._error("Usage: DIR <folder_path>")

#        print(f"folder_path = {args[0]}")
        folder_path = args[0]
        if not os.path.isdir(folder_path):
            return BusinessLogic._error("Folder does not exist")

        pattern = os.path.join(folder_path, "*.*")
#        print(f"pattern = {pattern}")
        files_list = glob.glob(pattern)
#        print(f"files_list = {files_list}")
        return BusinessLogic._success(files_list)

    def delete_command(args):
        if len(args) != 1:
            return BusinessLogic._error("Usage: DELETE <file_path>")

        file_path = args[0]
        if not os.path.isfile(file_path):
            return BusinessLogic._error("File does not exist")

        os.remove(file_path)
        return BusinessLogic._success("File deleted")

    def copy_command(args):
        if len(args) != 2:
            return BusinessLogic._error("Usage: COPY <source_file_path> <destination_file_path>")

        source_path = args[0]
        destination_path = args[1]

        if not os.path.isfile(source_path):
            return BusinessLogic._error("Source file does not exist")

        destination_folder = os.path.dirname(destination_path)
        if destination_folder and not os.path.isdir(destination_folder):
            return BusinessLogic._error("Destination folder does not exist")

        shutil.copy(source_path, destination_path)
        return BusinessLogic._success("File copied")

    def execute_command(args):
        if len(args) != 1:
            return BusinessLogic._error("Usage: EXECUTE <full_exe_path>")

        program_path = args[0]
        if not os.path.isfile(program_path):
            return BusinessLogic._error("Program does not exist. Use a full path")
        subprocess.call(program_path)
        return BusinessLogic._success("Program executed")


    def screenshot_take_command(args):
        if len(args) != 0:
            return BusinessLogic._error("Usage: SCREENSHOT_TAKE")

        try:
            image = pyautogui.screenshot()
            image.save(BusinessLogic.SCREENSHOT_PATH)
            return BusinessLogic._success(f"Screenshot saved on server: {Path(BusinessLogic.SCREENSHOT_PATH).resolve()}")
        except ImportError:
            return BusinessLogic._error("pyautogui is not installed. Run: pip install pyautogui")


    def photo_send_command(args):
        if len(args) != 0:
            return BusinessLogic._error("Usage: PHOTO_SEND")

        if not os.path.isfile(BusinessLogic.SCREENSHOT_PATH):
            return BusinessLogic._error("Screenshot file does not exist. Run SCREENSHOT_TAKE first")

        return BusinessLogic._success(BusinessLogic.SCREENSHOT_PATH,
                            BusinessLogic.BINARY_FILE)
