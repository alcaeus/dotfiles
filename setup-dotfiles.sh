#!/usr/bin/env bash

cd "$(dirname "${BASH_SOURCE}")";

# Claude's settings.json holds secrets in "env" that don't belong in this repo.
# Take everything from the repo, but keep the env values from the live file.
function syncClaudeSettings() {
	local repo="home/.claude/settings.json" live="$HOME/.claude/settings.json" merged;

	if [ ! -f "$live" ]; then
		cp "$repo" "$live";
		return;
	fi;

	merged="$(mktemp "$live.XXXXXX")" || return 1;
	if jq -s '.[0].env as $env | .[1] | if $env then .env = $env + (.env // {}) else . end' "$live" "$repo" > "$merged"; then
		mv "$merged" "$live";
	else
		rm -f "$merged";
		echo "Could not merge Claude settings, left $live unchanged" >&2;
		return 1;
	fi;
}

function doIt() {
	rsync --exclude ".DS_Store" --exclude "/.claude/settings.json" -avh --no-perms home/ ~;
	syncClaudeSettings;
}

if [ "$1" == "--force" -o "$1" == "-f" ]; then
	doIt;
else
	read -p "This may overwrite existing files in your home directory. Are you sure? (y/n) " -n 1;
	echo "";
	if [[ $REPLY =~ ^[Yy]$ ]]; then
		doIt;
	fi;
fi;
unset doIt syncClaudeSettings;
