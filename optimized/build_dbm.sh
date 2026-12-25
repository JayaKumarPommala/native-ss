#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
case "$(uname -s)" in
  Darwin) "${CXX:-c++}" -O2 -std=c++17 -dynamiclib dbm.cpp -o libdbm.so ;;
  Linux) "${CXX:-c++}" -O2 -std=c++17 -shared -fPIC dbm.cpp -o libdbm.so ;;
  *) echo "Use Linux, macOS, or Windows Subsystem for Linux." >&2; exit 1 ;;
esac
