# -*- coding: utf-8 -*-
# Python

"""Copyright (c) Alexander Fedotov.
This source code is licensed under the license found in the
LICENSE file in the root directory of this source tree.
"""
import json
import random
import importlib
import subprocess
import sys
import os
from yaml import safe_load as yl


# List of available machines
AVAILABLE_MACHINES = {
    'comprehending-machine',
    'thinking-machine',
    'reasoning-machine',
    'reflecting-machine',
    'judging-machine',
    'predicting-machine',
    'summarizing-machine',
    'analyzing-machine'
}
# package_name = 'machine-shop'
# module_name = 'machine_shop'


def read_machina_config(file_name):
    with open(file_name) as f:
        raw_yaml = f.read()
        config_dict = yl(raw_yaml)
    return config_dict


def machine_shop(machine_name: str, utterance: str, **kwargs):
    """ Spins up the requested machine package as a secure subprocess, pipes
        the text workload utterance into stdin, and grabs stdout output safely.
    """
    # try:
    #     machine = importlib.import_module(module_name)
    # except ImportError:
    #     print(f"'{package_name}' not found. Installing...")
    #     subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
    #
    #     # Refresh import caches so Python recognizes the newly installed package
    #     importlib.invalidate_caches()
    #     machine = importlib.import_module(module_name)
    #
    # print(f"Successfully imported {module_name}!")

    normalized_machine = machine_name.strip().lower()

    context = kwargs.get('context', '') + '\n\n'


    # Check whether the machine is available
    if normalized_machine not in AVAILABLE_MACHINES:
        return {
            'status': 'error',
            'error_type': 'absent_machine'
        }
    # for the call
    the_call = f'Machina-Ratiocinatrix: {machine_name}, {utterance}\n'
    # DEBUG: print out the call in terminal
    print('\n', the_call)
    # Form a valid query to the machine
    request = context + the_call

    # Execute Subprocess Pipeline
    initial_env = os.environ.copy()
    env_copy = os.environ.copy()
    try:
        os.environ["PATH"] = f"{env_copy['PATH']}:/home/alxfed/.local/bin"
        config_file = '/home/alxfed/credo/.env_machine'
        config_dict = read_machina_config(config_file)
        os.environ["GITHUB_TOKEN"] = config_dict.get('GITHUB_TOKEN', '')
        os.environ["PROVIDER"] = config_dict.get('PROVIDER', '')
        os.environ["PROVIDER_API_KEY"] = config_dict.get('PROVIDER_API_KEY', '')
        os.environ["MODEL"] = config_dict.get('MODEL', '')
        process = subprocess.Popen(
            [normalized_machine],
            # env=env_copy,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        # Send data and wait up to 3000 seconds
        stdout_capture, stderr_capture = process.communicate(input=request, timeout=3000)

        if process.returncode == 0:
            response = {
                'status': 'success',
                'output': stdout_capture.strip()
            }
            # DEBUG print out the machine response
            print(response['output'], '\n')
        else:
            response = {
                'status': 'machine_runtime_failure',
                'machine': machine_name,
                'exit_code': process.returncode,
                'error_log': stderr_capture.strip()
            }

    except subprocess.TimeoutExpired:
        process.kill()
        response = {
            'status': 'error',
            'error_type': 'timeout',
            'message': f"{machine_name} execution timed out after 3000 seconds."
        }
    except Exception as system_fault:
        response = {
            'status': 'error',
            'error_type': 'system_fault',
            'message': f'{machine_name} spawning failure: {str(system_fault)}'
        }
    finally:
        os.environ.clear()
        os.environ.update(env_copy)

    output_string = json.dumps(response)
    # DEBUG: Print out the result in terminal
    # print(f"{output_string}")

    return output_string


def get_weather(location):
    print(f'Executing weather tool for location: {location}')
    temperature = str(random.randint(70, 80))
    condition = random.choice(["Sunny", "Cloudy", "Overcast"])
    return {'temperature': temperature + 'F', 'condition': condition}
