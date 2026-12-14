#!/bin/sh
exec /usr/bin/python3 "$(dirname -- "$0")/manage.py" uninstall "$@"
