#!/bin/bash

# Install homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

brew bundle --file=brew/Brewfile

# GitHub CLI extensions (as-familiar needs `gh token`). Installing may require `gh auth login` first
for extension in Link-/gh-token github/gh-stack; do
    gh extension list | grep -q "$extension" || gh extension install "$extension"
done
