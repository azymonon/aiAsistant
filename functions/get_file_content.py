import os
MAX_CHARS = 10000

def get_file_content(working_directory, file_path):
    working_directory = os.path.abspath(working_directory)
    relative_dir = os.path.abspath(os.path.join(working_directory, file_path))
    if not relative_dir.startswith(working_directory):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(relative_dir):
        return f'Error: "{file_path}" is not a directory'
    try:
        with open(relative_dir, "r") as f:
            file_content_string = f.read(MAX_CHARS)
        if len(file_content_string) >= 10000:
            file_content_string += f'[...File "{file_path}" truncated at 10000 characters]'
        return file_content_string
    except Exception as err:
        return f"Error: {err}"
