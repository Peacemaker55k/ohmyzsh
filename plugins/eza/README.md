# eza plugin

This provides aliases that invoke the `eza` utility rather than `ls`.

To use it, add `eza` to the plugins array in your zshrc file:

```zsh
plugins=(... eza)
```

## Troubleshooting: plugin reports that eza is missing

The plugin checks for the `eza` executable when it is loaded. If it is not found,
loading stops with exit status 1 and this diagnostic:

```text
zsh eza plugin: eza not found in PATH. Install eza and ensure its executable directory is on PATH before loading this plugin.
```

Install eza using the instructions for your operating system from
[the eza project](https://github.com/eza-community/eza), then ensure the directory
containing the `eza` executable is included in `PATH` before Oh My Zsh loads
the plugin. Verify discovery with:

```zsh
command -v eza
eza --version
```

If `command -v eza` prints no path, correct `PATH` or the installation before
reloading the shell. The plugin cannot create the executable or repair a missing
installation automatically.

## Configuration

Configure the plugin with `zstyle` in the `:omz:plugins:eza` namespace before
Oh My Zsh loads the plugin.

### Available settings

| Setting | Values | Effect |
| --- | --- | --- |
| `dirs-first` | `yes/no` | Group directories first |
| `git-status` | `yes/no` | Add `--git` |
| `header` | `yes/no` | Add a header row |
| `links` | `yes/no` | Show hard links |
| `octal` | `yes/no` | Show permissions in octal |
| `inodes` | `yes/no` | Show inode numbers |
| `show-group` | `yes/no/smart` | Show group ownership |
| `icons` | `yes/no` | Show file icons |
| `color-scale` | `all/age/size` | Highlight selected fields |
| `color-scale-mode` | `gradient/fixed` | Select color scale mode |
| `size-prefix` | `binary/none/si` | Select size prefixes |
| `time-style` | eza time style | Set `--time-style` |
| `hyperlink` | `yes/no` | Enable terminal hyperlinks |

Example:

```zsh
zstyle ':omz:plugins:eza' 'dirs-first' yes
zstyle ':omz:plugins:eza' 'icons' yes
plugins=(... eza)
```

## Aliases

| Alias | Command | Description |
| --- | --- | --- |
| `la` | `eza -la` | List all entries in long format |
| `ldot` | `eza -ld .*` | List dotfiles |
| `lD` | `eza -lD` | List directories |
| `lDD` | `eza -laD` | List directories including dot-directories |
| `ll` | `eza -l` | Long listing |
| `ls` | `eza` | Plain listing |
| `lsd` | `eza -d` | List directories as entries |
| `lsdl` | `eza -dl` | Long directory listing |
| `lS` | `eza -l -ssize` | Sort by size |
| `lT` | `eza -l -snewest` | Sort by modification time |
