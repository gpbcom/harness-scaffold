#!/usr/bin/env bash
# Publish the files of one channel (Homebrew formula, winget or Scoop manifests) into its destination repository.
# A commit is pushed only when a file changed, so a second run on the same tag publishes nothing.
# Inputs, from the environment:
#   REPOSITORY         the destination, as owner/name (nothing is published when empty)
#   TOKEN              the token that writes to it, never printed (nothing is published when empty)
#   SOURCE             the folder whose files are copied
#   TARGET             the folder of the destination repository they are copied into
#   VERSION            the version being published
#   GITHUB_SERVER_URL  the server of the repository, https://github.com by default
#   GITHUB_OUTPUT      an optional file the state= line is appended to
set -euo pipefail

# Tell the workflow what happened: not-configured, already-published or published.
report_state() {
  if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
    printf 'state=%s\n' "$1" >>"$GITHUB_OUTPUT"
  fi
}

# No address is invented: an unconfigured destination is only reported.
if [[ -z "${REPOSITORY:-}" || -z "${TOKEN:-}" ]]; then
  echo "No destination is configured: nothing is published."
  report_state not-configured
  exit 0
fi

if [[ ! -d "$SOURCE" ]]; then
  echo "The folder $SOURCE does not exist."
  exit 2
fi

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
clone="$work/clone"

# The token travels in a header, so it is in no URL and in no printed line.
credential="$(printf 'x-access-token:%s' "$TOKEN" | base64 | tr -d '\n')"
header="http.extraheader=AUTHORIZATION: basic $credential"

if ! git -c "$header" clone --quiet --depth 1 "${GITHUB_SERVER_URL:-https://github.com}/$REPOSITORY.git" "$clone"; then
  echo "The repository $REPOSITORY could not be cloned."
  exit 1
fi

mkdir -p "$clone/$TARGET"
cp -R "$SOURCE/." "$clone/$TARGET/"

changes="$(git -C "$clone" status --porcelain)"
if [[ -z "$changes" ]]; then
  echo "Version $VERSION is already published to $REPOSITORY."
  report_state already-published
  exit 0
fi

export GIT_AUTHOR_NAME="github-actions[bot]"
export GIT_AUTHOR_EMAIL="41898282+github-actions[bot]@users.noreply.github.com"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME"
export GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
git -C "$clone" add --all
git -C "$clone" commit --quiet --message "hscaffold $VERSION"

branch="$(git -C "$clone" symbolic-ref --short HEAD)"
if ! git -C "$clone" -c "$header" push --quiet origin "HEAD:refs/heads/$branch"; then
  echo "The repository $REPOSITORY could not be pushed."
  exit 1
fi

echo "Published version $VERSION to $REPOSITORY."
report_state published
