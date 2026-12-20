# -*- coding: utf-8 -*-
# Python

"""Copyright (c) Alexander Fedotov.
This source code is licensed under the license found in the
LICENSE file in the root directory of this source tree.
"""
from os import environ
from ..functions import *
from ..utilities import *

api_key = environ.get('XAI_API_KEY', '')
default_model = environ.get('XAI_DEFAULT_MODEL', 'grok-4.6')
api_base = environ.get('XAI_API_BASE', 'https://api.x.ai/v1')


# Set the mandatory headers
headers = {
    'Content-Type': 'application/json',
    'Authorization': f'Bearer {api_key}',
    'User-Agent': 'Machina-Ratiocinatrix'
}


def decode_output(output):
    # Parse the result
    text = ''; thoughts = ''
    for part in output:
        part_type = part.get('type', None)
        if part_type == 'message':
            text = ' '.join([chunk['text'] for chunk in part['content'] if chunk['type'] == 'output_text'])
        elif part_type == 'reasoning':
            thoughts = ' '.join([chunk['text'] for chunk in part['summary'] if chunk['type'] == 'summary_text'])
    function_calls = [part for part in output if part['type'] == 'function_call']
    return thoughts, text, function_calls


def respond(messages=None, instructions=None, tools=None, **kwargs):
    ''' All parameters should be in kwargs, but they are optional
    '''
    # Receive the instruction
    instruction = kwargs.get('system_instruction', instructions)

    # Define the initial payload
    payload = {
        'model':            kwargs.get('model', default_model),
        'instructions':     instruction,
        'input':            messages,
        'max_output_tokens': kwargs.get('max_tokens', 132000),
        'prompt_cache_retention': 'in_memory',
        'include': ['reasoning.encrypted_content'],
        'reasoning': {
            'effort': 'high',
            'summary': 'detailed'
        }
    }
    # Tools if there are some
    if tools:
        payload['tools'] = tools
        payload['tool_choice'] = 'auto'

    # The complete chain of thought
    all_thoughts = ''

    while True:
        # Query the API
        result = result = query(payload, headers,
                       url_suffix='/responses',
                       url_prefix=api_base)
        # id of the response
        response_id = result['id']
        thoughts, text, function_calls = decode_output(result.get('output', {}))
        all_thoughts += thoughts + '\n'

        if function_calls:
            function_outputs_messages = []
            for function_call in function_calls:
                call_id = function_call.get('call_id')
                func_name = function_call.get('name')
                func_args_str = function_call.get('arguments', '{}')
                # Look up tool by name in globals and caller frames
                func = get_function(func_name)
                func_args = get_func_args(func_args_str)
                result = call_function(func, func_args)

                tool_message = {
                    'type': 'function_call_output',
                    'call_id': call_id,
                    'output': result
                }
                function_outputs_messages.append(tool_message)

            # Now that all responses have been gathered
            # we can change the payload and send them back
            payload['instructions'] = None # must be removed if response_id
            payload['previous_response_id'] = response_id
            payload['input'] = function_outputs_messages
        else:
            break

    return all_thoughts, text


if __name__ == '__main__':
    ...