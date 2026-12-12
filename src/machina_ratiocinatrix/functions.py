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
    # 'judging-machine',
    # 'predicting-machine',
    # 'summarizing-machine',
    # 'analyzing-machine'
}


def machine_shop(machine_name, task, **additional):
    """ The activator of machines
    """
    print('Received: ', machine_name, task)
    response = f"{machine_name}: I don't know. I can't help you with this."
    return response


def execute_machine_shop(call_id: str, machine_name: str, payload: str) -> dict:
    """ Spins up the requested machine package as a secure subprocess, pipes
        the text workload payload into stdin, and grabs stdout output safely.
    """
    normalized_machine = machine_name.strip().lower()

    # Check whether the machine is available
    if normalized_machine not in AVAILABLE_MACHINES:
        return {
            'role': 'tool',
            'tool_call_id': call_id,
            'content': json.dumps({
                'status': 'error',
                'error_type': 'unregistered_machine',
                'message': f"Execution rejected. Engine '{machine_name}' is not allowed.",
                'allowed_inventory': sorted(list(AVAILABLE_MACHINES))
            })
        }

    # Execute Subprocess Pipeline
    try:
        process = subprocess.Popen(
            [normalized_machine], # Executes the package via active environment
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # Send data and wait up to 60 seconds
        stdout_capture, stderr_capture = process.communicate(input=payload, timeout=60)

        if process.returncode == 0:
            response = {
                'status': 'success',
                'engine': normalized_machine,
                'output': stdout_capture.strip()
            }
        else:
            response = {
                'status': 'engine_runtime_failure',
                'engine': normalized_machine,
                'exit_code': process.returncode,
                'error_log': stderr_capture.strip()
            }

    except subprocess.TimeoutExpired:
        process.kill()
        response = {
            'status': 'error',
            'error_type': 'timeout',
            'message': f"Engine '{normalized_machine}' execution timed out after 60 seconds."
        }
    except Exception as system_fault:
        response = {
            'status': 'error',
            'error_type': 'system_fault',
            'message': f'Subprocess spawning failure: {str(system_fault)}'
        }

    return {
        'role': 'tool',
        'tool_call_id': call_id,
        'content': json.dumps(response)
    }


def get_weather(location):
    print(f'Executing weather tool for location: {location}')
    temperature = str(random.randint(70, 80))
    condition = random.choice(["Sunny", "Cloudy", "Overcast"])
    return {'temperature': temperature + 'F', 'condition': condition}


'''
{
  'name': 'execute_semantic_operation',
  'description': 'Executes a meaning-driven or conceptual transformation over the active text context.',
  'parameters': {
    'type': 'object',
    'properties': {
      'verb': {
        'type': 'string',
        'description': 'The specific high-level semantic action to perform.',
        'enum': ['summarize', 'criticize', 'hypothesize', 'metaphorize', 'analyze', 'synthesize']
      },
      'utterance': {
        'type': 'string',
        'description': 'A natural language explanation or instruction details for *how* the verb should be applied to the current context.'
      }
    },
    'required': ['verb', 'utterance']
  }
}
{
  'name': 'execute_semantic_operation',
  'description': 'Executes a conceptual, meaning-driven transformation over the active text context.',
  'parameters': {
    'type': 'object',
    'properties': {
      'verb': {
        'type': 'string',
        'description': 'A single imperative verb representing the core analytical or creative action required (e.g., 'summarize', 'criticize', 'hypothesize', 'verify').'
      },
      'utterance': {
        'type': 'string',
        'description': 'The detailed execution instruction for how the verb should be applied to the current context.'
      }
    },
    'required': ['verb', 'utterance']
  }
}
final
{
  'name': 'semantic_operation',
  'description': 'Executes a conceptual, meaning-driven transformation or analysis over the shared text context.',
  'parameters': {
    'type': 'object',
    'properties': {
      'verb': {
        'type': 'string',
        'description': 'A single lowercase action verb defining the semantic operation to perform (e.g., 'summarize', 'criticize', 'hypothesize', 'metaphorize').'
      },
      'utterance': {
        'type': 'string',
        'description': 'The detailed execution instruction provided by the calling agent explaining exactly how to execute this operation over the current context.'
      }
    },
    'required': ['verb', 'utterance']
  }
}
{
  'name': 'machine_shop',
  'description': 'Deploys a specialized local processing micro-engine package as a system subprocess to execute complex text workloads and return stdout analytics.',
  'parameters': {
    'type': 'object',
    'properties': {
      'machine_name': {
        'type': 'string',
        'description': 'The exact name of the target PyPI engine package. Choose carefully based on capabilities:\n- 'thinking-machine': Deep critical thinking, multi-perspective analysis, conceptual exploration.\n- 'reasoning-machine': Step-by-step logical deduction, problem-solving, structured ratiocination.\n- 'judging-machine': Quality assessments, formal critiques, appraisals, audits.\n- 'predicting-machine': Forecasting, trend projection, timeline calculation.\n- 'summarizing-machine': Core insight extraction, distillation, shortening inputs.\n- 'analyzing-machine': Technical structure processing, pattern dissection, data deconstruction.'
      },
      'payload': {
        'type': 'string',
        'description': 'The input text text, data context, or core instructions to pass directly into the machine's stdin execution pipe.'
      }
    },
    'required': ['machine_name', 'payload']
  }
}

'''
'''
The exact name of the target PyPI engine package. Choose carefully based on capabilities:
- 'thinking-machine': Deep critical thinking, multi-perspective analysis, conceptual exploration.
- 'reasoning-machine': Step-by-step logical deduction, problem-solving, structured ratiocination.
- 'judging-machine': Quality assessments, formal critiques, appraisals, audits.
- 'predicting-machine': Forecasting, trend projection, timeline calculation.
- 'summarizing-machine': Core insight extraction, distillation, shortening inputs.
- 'analyzing-machine': Technical structure processing, pattern dissection, data deconstruction.

'''