# Homebrew holds only what mise cannot install. mise itself is standalone in ~/.local/bin,
# and common/mise/config.toml owns the runtimes and command-line tools.

# Taps
tap "nikitabobko/tap"
tap "mattt/tap"

# Window Management
cask "aerospace"

# Terminal
cask "ghostty"

# Apps
cask "bitwarden"
cask "obsidian"
cask "imcp"
cask "capso"
cask "localsend"
# adopt takes over a copy that was installed by hand instead of failing on it
cask "visual-studio-code", args: { adopt: true }
# Git's credential helper for Azure DevOps (~/.gitconfig points at its install path)
cask "git-credential-manager"

# Dev Tools
brew "openssl"
brew "azure-cli"
# jq stays here: macOS ships /usr/bin/jq, and a mise shim would shadow it in scripts and LaunchAgents too.
brew "jq"

# Fonts
cask "font-jetbrains-mono-nerd-font"
cask "font-hack-nerd-font"
cask "font-fira-code-nerd-font"
