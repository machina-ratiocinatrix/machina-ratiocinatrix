# -*- coding: utf-8 -*-
# Python

"""Copyright (c) Alexander Fedotov.
This source code is licensed under the license found in the
LICENSE file in the root directory of this source tree.
"""
import json
import urllib.request
import urllib.error
from os import environ
from ..functions import *
from ..utilities import *


# The configuration.
api_key = environ.get('CHINF_API_KEY', '')
default_model = environ.get('CHINF_DEFAULT_MODEL', 'flint-v1.1')
api_base = environ.get('CHINF_API_BASE', 'https://api.cheaperinference.com/v1')

# Set the mandatory headers
headers = {
    'Content-Type': 'application/json',
    'Authorization': f'Bearer {api_key}',
    'X-CI-Model-Lock': True,
    'User-Agent': 'Machina-Ratiocinatrix'
}


def respond(messages=None, instructions=None, tools=None, **kwargs):
    """ All parameters should be in kwargs, but they are optional
    """
    # Receive the instruction
    instruction = kwargs.get('system_instruction', instructions)
    first_message = [dict(role='system', content=instruction)] if instruction else []

    # add contents and user text to the first (instruction) message
    first_message.extend(messages)
    instruction_and_contents = first_message

    # Define the initial payload
    payload = {
        'model':            kwargs.get('model', default_model),
        'messages':         instruction_and_contents,
        'max_tokens':       kwargs.get('max_tokens', 132000),
        'reasoning_effort': kwargs.get('reasoning_effort', 'low'),
        'stream': False
    }
    # Tools if there are some
    if tools:
        payload['tools'] = tools
        payload['parallel_tool_calls'] = True
        payload['tool_choice'] = 'auto'

    while True:
        # Query the API
        result = query(payload, headers,
                       url_suffix='/chat/completions',
                       url_prefix=api_base)
        choices = result.get('choices', [])
        if choices:
            message = choices[0]['message']
            instruction_and_contents.append(message)
            thoughts = message.get('reasoning') or message.get('reasoning_content') or ''
            text = message.get('content', '')
            function_calls = message.get('tool_calls', [])

        else:
            thoughts = ''
            text = ''
            function_calls = []

        if function_calls:
            # Call all requested functions and create response messages.
            for function_call in function_calls:
                call_id = function_call.get('id')
                func_def = function_call.get('function')
                func_name = func_def.get('name', '')
                func_args_str = func_def.get('arguments', '{}')

                func = get_function(func_name)
                func_args = get_func_args(func_args_str)
                result = call_function(func, func_args)

                tool_message = {
                    'role': 'tool',
                    'tool_call_id': call_id,
                    'content': result
                }
                # Add the response
                instruction_and_contents.append(tool_message)
        else:
            break

    return thoughts, text


if __name__ == '__main__':
    ...