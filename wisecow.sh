#!/usr/bin/env bash

SRVPORT=4499
RSPFILE=response

rm -f "$RSPFILE"
mkfifo "$RSPFILE"

trap 'rm -f "$RSPFILE"; exit 0' INT TERM

get_api() {
	read -r line
	echo "$line"
}

handleRequest() {
	get_api
	mod=$(fortune)
	body="<pre>$(printf '%s' "$mod" | cowsay)</pre>"
	len=$(printf '%s' "$body" | wc -c | tr -d ' ')

	printf 'HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: %s\r\nConnection: close\r\n\r\n%s' "$len" "$body" > "$RSPFILE"
}

prerequisites() {
	command -v cowsay >/dev/null 2>&1 &&
	command -v fortune >/dev/null 2>&1 &&
	command -v nc >/dev/null 2>&1 || {
		echo "Install prerequisites."
		exit 1
	}
}

main() {
	prerequisites
	echo "Wisdom served on port=$SRVPORT..."

	while true; do
		cat "$RSPFILE" | nc -lN "$SRVPORT" | handleRequest
		sleep 0.01
	done
}

main
