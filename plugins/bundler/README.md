# Bundler

This plugin adds completion for basic Bundler commands, as well as aliases and helper functions
for an easier experience with Bundler.

To use it, add `bundler` to the plugins array in your zshrc file:

```zsh
plugins=(... bundler)
```

## Aliases

| Alias | Command | Description |
| --- | --- | --- |
| `ba` | `bundle add` | Add a gem to the Gemfile |
| `bck` | `bundle check` | Check installed dependencies |
| `bcn` | `bundle clean` | Remove unused gems |
| `be` | `bundle exec` | Execute a command in the bundle |
| `bi` | `bundle install` | Install dependencies |
| `bl` | `bundle list` | List bundled gems |
| `bo` | `bundle open` | Open a gem's source |
| `bout` | `bundle outdated` | List outdated gems |
| `bp` | `bundle package` | Package required gems |
| `bu` | `bundle update` | Update gems |
| `bua` | `bundle update --all` | Update all gems |

## Gem wrappers

Common gem executables are wrapped so they run through Bundler when the current directory
is inside a project containing `Gemfile` or `gems.rb`.

- If `./bin/NAME` exists, that binstub is executed directly.
- Otherwise, the wrapper runs `bundle exec NAME ...`.
- If Bundler is unavailable or the current directory is outside a bundled project, the
  executable is run directly from `PATH`.

Arguments are forwarded individually. Spaces and wildcard characters in an argument are
preserved, and all test fixtures can use a temporary working directory and temporary
`PATH` without changing the user's Ruby or Bundler configuration.

## Settings

Set these before loading the plugin to customize wrapped executables:

```zsh
BUNDLED_COMMANDS=(rubocop)
UNBUNDLED_COMMANDS=(foreman spin)
plugins=(... bundler ...)
```

Use executable names, not gem names. The plugin includes common commands such as `rake`,
`rspec`, `rubocop`, `thor` and `unicorn_rails` by default.
