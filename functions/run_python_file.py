import os
import subprocess
import sys

def run_python_file(working_directory, file_path, args=[]):
    try:
        working_directory = os.path.abspath(working_directory)
        relative_dir = os.path.abspath(os.path.join(working_directory, file_path))
        if not relative_dir.startswith(working_directory):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.exists(relative_dir):
            return f'Error: File "{file_path}" not found.'
        if file_path.split('.')[-1] != 'py':
            return f'Error: "{file_path}" is not a Python file.'
        result = subprocess.run([sys.executable, file_path] + args,
                    stdout=subprocess.PIPE, 
                        stderr=subprocess.PIPE, 
                        text=True,
                        timeout=30, 
                        cwd=working_directory)
        if result.returncode != 0:
            return f"Process exited with code {result.returncode}"
        return f"STDOUT: {result.stdout}\nSTDERR: {(result.stderr)}"
    except Exception as err:
        return f"Error: executing Python file: {err}"
