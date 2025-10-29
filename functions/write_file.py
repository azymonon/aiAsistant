import os

def write_file(working_directory, file_path, content):
    working_directory = os.path.abspath(working_directory)
    relative_dir = os.path.abspath(os.path.join(working_directory, file_path))
    if not relative_dir.startswith(working_directory):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(os.path.dirname(relative_dir)):
        os.makedirs(os.path.exists(os.path.dirname(relative_dir)))
    with open(relative_dir, "w") as f:
        f.write(content)

    return (f'Successfully wrote to "{file_path}" ({len(content)} characters written)')
            