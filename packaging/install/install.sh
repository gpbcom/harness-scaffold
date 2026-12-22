#!/bin/sh
# Install hscaffold from a release: sh install.sh, or curl -fsSL <url> | sh.
set -eu

tmp=""
stage=""
wrapper=""

cleanup() {
    rm -rf "${tmp:-}" "${stage:-}"
    if [ -n "${wrapper:-}" ]; then rm -f "$wrapper"; fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# fail <exit code> <cause> <action>: print the two sentences on stderr and stop.
fail() {
    code=$1
    printf '%s\n%s\n' "$2" "$3" >&2
    exit "$code"
}

# valid_url <url>: succeed for https, or http on the loopback host.
valid_url() {
    case "$1" in
    https://?*) return 0 ;;
    http://*)
        authority=${1#http://}
        authority=${authority%%/*}
        case "$authority" in
        127.0.0.1 | localhost) return 0 ;;
        127.0.0.1:* | localhost:*)
            port=${authority#*:}
            case "$port" in
            '' | *[!0-9]*) return 1 ;;
            esac
            return 0
            ;;
        esac
        ;;
    esac
    return 1
}

# fetch <url> <file>: download one file with curl, else wget.
fetch() {
    if [ "$downloader" = curl ]; then
        if [ "$secure" = yes ]; then
            curl -fsSL --proto '=https' -o "$2" "$1"
        else
            curl -fsSL -o "$2" "$1"
        fi
    else
        wget -q -O "$2" "$1"
    fi
}

# digest <file>: print the SHA-256 of a file in lower case.
digest() {
    if command -v sha256sum >/dev/null 2>&1; then
        sha256sum "$1" | awk '{ print tolower($1) }'
    elif command -v shasum >/dev/null 2>&1; then
        shasum -a 256 "$1" | awk '{ print tolower($1) }'
    else
        fail 1 "Neither sha256sum nor shasum is available to check the download." \
            "Install one of them, then run install.sh again."
    fi
}

version=${HSCAFFOLD_VERSION:-}
if [ -n "$version" ]; then
    if ! printf '%s\n' "$version" | grep -Eq '^v?[0-9][0-9A-Za-z.+-]*$'; then
        fail 2 "The setting HSCAFFOLD_VERSION is not a version." \
            "Fix the setting, then run install.sh again."
    fi
    version=${version#v}
fi
base=${HSCAFFOLD_DOWNLOAD_URL:-https://github.com/gpbcom/harness-scaffold/releases}
while [ "${base%/}" != "$base" ]; do base=${base%/}; done
if ! valid_url "$base"; then
    fail 2 "The setting HSCAFFOLD_DOWNLOAD_URL must start with https:// or point to the local host." \
        "Fix the setting, then run install.sh again."
fi
secure=no
case "$base" in https://*) secure=yes ;; esac
dir=${HSCAFFOLD_INSTALL_DIR:-${HOME:-}/.local/bin}
share=${XDG_DATA_HOME:-${HOME:-}/.local/share}
if [ -z "$dir" ] || [ -z "$share" ] || [ "$dir" = "/.local/bin" ]; then
    fail 2 "The folders to install into cannot be found because HOME is not set." \
        "Set HOME or HSCAFFOLD_INSTALL_DIR, then run install.sh again."
fi
program=$share/hscaffold
entry=$dir/hscaffold

system=$(uname -s)
machine=$(uname -m)
case "$system" in
Linux) os=linux ;;
Darwin) os=macos ;;
*) os="" ;;
esac
case "$machine" in
x86_64 | amd64) arch=x86_64 ;;
arm64 | aarch64) arch=arm64 ;;
*) arch="" ;;
esac
if [ -z "$os" ] || [ -z "$arch" ]; then
    fail 1 "The system $system on $machine is not supported." \
        "Use linux-x86_64, linux-arm64, macos-x86_64 or macos-arm64."
fi
platform=$os-$arch

if command -v curl >/dev/null 2>&1; then
    downloader=curl
elif command -v wget >/dev/null 2>&1; then
    downloader=wget
else
    fail 1 "Neither curl nor wget is available to download the release." \
        "Install one of them, then run install.sh again."
fi

if [ -n "$version" ]; then
    release=$base/download/v$version
else
    release=$base/latest/download
fi
tmp=$(mktemp -d)
if ! fetch "$release/SHA256SUMS" "$tmp/SHA256SUMS"; then
    fail 1 "The file SHA256SUMS could not be downloaded from $release." \
        "Check the version and the network, then run install.sh again."
fi
suffix=-$platform.tar.gz
if [ -n "$version" ]; then
    line=$(awk -v n="hscaffold-$version$suffix" '$2 == n { print; exit }' "$tmp/SHA256SUMS")
else
    line=$(awk -v s="$suffix" 'index($2, "hscaffold-") == 1 && length($2) > length(s) &&
        substr($2, length($2) - length(s) + 1) == s { print; exit }' "$tmp/SHA256SUMS")
fi
if [ -z "$line" ]; then
    fail 1 "The release holds no archive for $platform." \
        "Pick another version or platform, then run install.sh again."
fi
expected=$(printf '%s\n' "$line" | awk '{ print tolower($1) }')
archive=$(printf '%s\n' "$line" | awk '{ print $2 }')
if [ -z "$version" ]; then
    version=${archive#hscaffold-}
    version=${version%"$suffix"}
fi

if [ -x "$entry" ] && "$entry" --version 2>/dev/null | grep -qF "$version"; then
    printf 'hscaffold %s is already installed in %s.\nNothing to do.\n' "$version" "$entry"
    exit 0
fi

# Download, check and unpack.
if ! fetch "$release/$archive" "$tmp/$archive"; then
    fail 1 "The archive $archive could not be downloaded." \
        "Check the network, then run install.sh again."
fi
computed=$(digest "$tmp/$archive")
if [ "$computed" != "$expected" ]; then
    fail 1 "The archive $archive has the digest $computed, not the expected $expected." \
        "Do not use it, then run install.sh again later."
fi
mkdir -p "$share" "$dir"
stage=$(mktemp -d "$share/.hscaffold-stage.XXXXXX")
if ! tar -xzf "$tmp/$archive" -C "$stage" --strip-components=1 2>/dev/null; then
    fail 1 "The archive $archive could not be unpacked." \
        "Check the disk space, then run install.sh again."
fi
chmod 755 "$stage"
rm -rf "$program"
mv "$stage" "$program"
stage=""

wrapper=$dir/.hscaffold.$$
printf '%s\n' '#!/bin/sh' "exec \"$program/hscaffold\" \"\$@\"" >"$wrapper"
chmod 755 "$wrapper"
mv "$wrapper" "$entry"
wrapper=""

printf 'Installed hscaffold %s in %s.\n' "$version" "$entry"
if ! "$entry" --version; then
    fail 1 "The installed program did not report its version." \
        "Remove $program and $entry, then run install.sh again."
fi
case ":$PATH:" in
*":$dir:"*) ;;
*)
    case "$(basename "${SHELL:-sh}")" in
    fish) printf 'fish_add_path %s\n' "$dir" ;;
    *) printf '%s\n' "export PATH=\"$dir:\$PATH\"" ;;
    esac
    ;;
esac
