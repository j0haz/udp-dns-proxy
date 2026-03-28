#!/bin/bash

# sudo -k bash ./local_dnat/lo_dns_redirect.sh

which python3 # ensure right python path if you are using venv

PYTHONPATH=.. python3 tests.py