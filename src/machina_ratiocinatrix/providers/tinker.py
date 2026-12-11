# -*- coding: utf-8 -*-
# Python

"""Copyright (c) Alexander Fedotov.
This source code is licensed under the license found in the
LICENSE file in the root directory of this source tree.
"""
import urllib.request
import urllib.error
from os import environ
from ..functions import *
from ..utilities import *


api_key = environ.get('TINKER_API_KEY', '')
default_model = environ.get('TINKER_DEFAULT_MODEL', 'thinkingmachines/Inkling')
api_base_oai = environ.get('TINKER_OAI_API_BASE', 'https://tinker.thinkingmachines.dev/services/tinker-prod/oai/api/v1')
api_base_ant = environ.get('TINKER_ANT_API_BASE', 'https://tinker.thinkingmachines.dev/services/tinker-prod/anthropic/api/v1')


# Set the mandatory headers
headers = {
    'Content-Type': 'application/json',
    'Authorization': f'Bearer {api_key}',
    'User-Agent': 'Machina-Ratiocinatrix'
}


def decode(output):
    text = ''
    thoughts = ''
    for chunk in output:
        chunk_type = chunk.get('type', '')
        if chunk_type == 'text':
            addition = chunk.get('text', '')
            if addition not in ('\n\n', '\n'):
                text += addition

        elif chunk_type == 'thinking':
            thoughts += chunk.get('thinking', '')
    function_calls = [part for part in output if part['type'] == 'tool_use']

    return thoughts, text, function_calls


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
    '''
    '''
    instruction         = kwargs.get('system_instruction', instructions)
    first_message       = [dict(role='system', content=instruction)] if instruction else []

    # contents can come in kwards or as an argument
    messages            = kwargs.get('messages', messages)

    first_message.extend(messages)
    instruction_and_contents = first_message

    payload = {
        'model': kwargs.get('model', default_model),
        'messages': instruction_and_contents,
        # 'response_format':          kwargs.get('response_format',{'type': 'text'}),
        'temperature': kwargs.get('temperature', 1),  # 0.0 to 2.0
        'max_tokens': kwargs.get('max_tokens', 4096),
        'top_p': kwargs.get('top_p', 0.9),
        'separate_reasoning': True,
        'reasoning_effort': kwargs.get('reasoning_effort', 'high'),  # 'low', 'medium', 'high'
        'stream': False
    }
    if tools:
        payload['tools'] = tools
        payload['parallel_tool_calls'] = True
        payload['tool_choice'] = 'auto'

    while True:
        # Query the API
        result = query(payload, headers,
                       url_suffix='/chat/completions',
                       url_prefix=api_base_oai)
        completion_message = result['choices'][0]['message']
        instruction_and_contents.append(completion_message)
        thoughts = completion_message.get('reasoning_content', '')
        text = completion_message.get('content', '')
        function_calls = completion_message.get('tool_calls', [])

        if function_calls:
            # Call all requested functions and create response messages.
            for function_call in function_calls:
                call_id = function_call.get('id')
                func_def = function_call.get('function')
                func_name = func_def.get('name', '')
                func_args_str = func_def.get('arguments', {})
                # Look up tool by name in globals and caller frames
                func = get_function(func_name)
                func_args = get_func_args(func_args_str)
                result = call_function(func, func_args)

                tool_message = {
                    'role': 'tool',
                    'tool_call_id': call_id,
                    'content': result
                }
                instruction_and_contents.append(tool_message)
        else:
            break

    return thoughts, text


if __name__ == '__main__':
   ...
