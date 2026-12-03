#!/bin/zsh
set -e

HERE=${0:A:h}
STARTER="$HERE/Showcase_starten.pyw"

PYTHON=""
for candidate in \
  /Library/Frameworks/Python.framework/Versions/3.14/bin/python3 \
  /opt/homebrew/bin/python3 \
  /usr/local/bin/python3 \
  /usr/bin/python3
do
  if [[ -x "$candidate" ]]; then
    PYTHON="$candidate"
    break
  fi
done

if [[ -z "$PYTHON" ]]; then
  PYTHON=$(command -v python3 2>/dev/null || true)
fi

if [[ -z "$PYTHON" || ! -x "$PYTHON" ]]; then
  /usr/bin/osascript -e 'display alert "Glide Showcase" message "Python 3 wurde nicht gefunden. Bitte einen macOS-Python-Interpreter installieren oder den Terminalstart verwenden."'
  exit 1
fi

exec "$PYTHON" -B "$STARTER"
