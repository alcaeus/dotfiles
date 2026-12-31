#!/bin/bash
source ~/.bash_profile;

cd "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/"

brew bundle --file=brew/Brewfile-php

cd "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/php/"

for version in *; do
    # Install PHP config files
    mkdir -p $(brew --prefix)/etc/php/$version/conf.d/
    echo "memory_limit=-1" > $(brew --prefix)/etc/php/$version/conf.d/memory_limit.ini
done
