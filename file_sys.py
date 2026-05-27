import os

def list_files_in_directory(directory: str):
    """Lists all files in the given directory."""
    try:
        with os.scandir(directory) as entries:
            for entry in entries:
                if entry.is_file():
                    print(f"File: {entry.name}")
                elif entry.is_dir():
                    print(f"Directory: {entry.name}")
    except FileNotFoundError:
        print(f"Directory '{directory}' not found.")
    except PermissionError:
        print(f"Permission denied for directory '{directory}'.")

if __name__ == "__main__":
    directory_to_list = "/"
    list_files_in_directory(directory_to_list)