# -*- coding: utf-8 -*-
# Python

"""Copyright (c) Alexander Fedotov.
This source code is licensed under the license found in the
LICENSE file in the root directory of this source tree.
"""


def machine_shop(machine_name, task, **additional):
    print('Received: ', machine_name, task)
    response = f"{machine_name}: I don't know. I can't help you with this."
    return response


def get_weather(location):
    # print(f"Executing weather tool for location: {location}")
    return {"temperature": "72F", "condition": "Sunny"}

