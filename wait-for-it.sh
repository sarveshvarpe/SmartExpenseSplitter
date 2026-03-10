#!/usr/bin/env bash
# wait-for-it.sh
# Based on: https://github.com/vishnubob/wait-for-it

host="$1"
shift
port="$1"
shift

until nc -z -v -w30 "$host" "$port"; do
  echo "Waiting for database connection at $host:$port..."
  # wait for 5 seconds before check again
  sleep 5
done
echo "$host:$port is ready!"
exec "$@"
