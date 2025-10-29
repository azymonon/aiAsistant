import os

def get_files_info(working_directory, directory="."):
    results = []
    working_directory = os.path.abspath(working_directory)
    relative_dir = os.path.abspath(os.path.join(working_directory, directory))
    if not relative_dir.startswith(working_directory):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(relative_dir):
        return f'Error: "{directory}" is not a directory'
    try:
        for item in os.listdir(relative_dir):
            results.append(f"- {item}: file_size={os.path.getsize(os.path.join(relative_dir, item))} bytes, is_dir={os.path.isdir(os.path.join(relative_dir, item))}")
        return '\n'.join(results)
    except Exception as err:
        return f"Got an {err}"
