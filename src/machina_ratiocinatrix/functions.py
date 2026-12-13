# -*- coding: utf-8 -*-
# Python

"""Copyright (c) Alexander Fedotov.
This source code is licensed under the license found in the
LICENSE file in the root directory of this source tree.
"""
import json
import subprocess
import random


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


def machine_shop(machine_name: str, utterance: str, **kwargs):
    """ Spins up the requested machine package as a secure subprocess, pipes
        the text workload utterance into stdin, and grabs stdout output safely.
    """
    normalized_machine = machine_name.strip().lower()

    context = kwargs.get('context', '') + '\n\n'


    # Check whether the machine is available
    if normalized_machine not in AVAILABLE_MACHINES:
        return {
            'status': 'error',
            'error_type': 'absent_machine'
        }
    # Form a valid query to the machine
    request = context + f'Machina-Ratiocinatrix: {machine_name}, {utterance}\n\n'

    # DEBUG: print out the request in terminal
    print(request)

    # Execute Subprocess Pipeline
    try:
        process = subprocess.Popen(
            [normalized_machine], # Executes the package via active environment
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
                # 'machine': normalized_machine,
                'output': stdout_capture.strip()
            }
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

    output_string = json.dumps(response)
    # DEBUG: Print out the result in terminal
    print(f"{output_string}")

    return output_string


def get_weather(location):
    print(f'Executing weather tool for location: {location}')
    temperature = str(random.randint(70, 80))
    condition = random.choice(["Sunny", "Cloudy", "Overcast"])
    return {'temperature': temperature + 'F', 'condition': condition}
