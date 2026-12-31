#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
version="$(cat .hugo-version)"
case "$(uname -m)" in
  x86_64) arch=amd64 ;;
  aarch64|arm64) arch=arm64 ;;
  *) echo "Unsupported architecture" >&2; exit 1 ;;
esac
destination="${1:-$HOME/.local/bin}"
mkdir -p "$destination"
destination="$(cd "$destination" && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
file="hugo_${version}_linux-${arch}.tar.gz"
checksums="hugo_${version}_checksums.txt"
base="https://github.com/gohugoio/hugo/releases/download/v${version}"
curl -fsSL --retry 3 "$base/$file" -o "$file"
curl -fsSL --retry 3 "$base/$checksums" -o "$checksums"
awk -v f="$file" '$2 == f {print; found=1} END {if (!found) exit 1}' "$checksums" | sha256sum -c -
tar -xzf "$file" hugo
install -m 755 hugo "$destination/hugo"
"$destination/hugo" version
