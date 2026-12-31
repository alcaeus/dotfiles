# Load the shell dotfiles, and then some:
# * ~/.path can be used to extend `$PATH`.
# * ~/.extra can be used for other settings you don’t want to commit.
for file in ~/.{inputrc,path,zshprompt,exports,aliases,functions,extra,completions}; do
	[ -r "$file" ] && [ -f "$file" ] && source "$file";
done;
unset file;

if type brew &>/dev/null; then
  FPATH="$(brew --prefix)/share/zsh/site-functions:$(brew --prefix)/share/zsh-completions:${FPATH}"

  autoload -Uz compinit
  compinit -u
  setopt always_to_end
fi

ulimit -n 10000

export PATH="$HOME/.local/bin:$PATH"

# >>> claude-multiprofile >>>
# Managed by claude-multiprofile. Edits inside this block may be overwritten.
# Run `claude-multiprofile list` to see what's configured.
# updated 2026-11-20T09:05:31.899Z

alias claude-laravel='CLAUDE_CONFIG_DIR="/Users/alcaeus/.claude-laravel" claude'

# <<< claude-multiprofile <<<
