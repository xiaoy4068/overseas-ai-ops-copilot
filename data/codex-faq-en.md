# Codex official docs corpus (English summaries, 2026-12-23)
Note: summaries of official documentation; each entry links to the source. Check the official page for the latest details.

## What is Codex
Source: https://developers.openai.com/codex
Content: Codex is OpenAI's AI coding agent. It works in ChatGPT, in your editor (IDE extension), and in the terminal (CLI), all connected by your ChatGPT account. It can read your codebase, edit files, and run commands to help with features, refactors, and code reviews.

## Four ways to use Codex
Source: https://developers.openai.com/codex/quickstart
Content: 1) Codex in ChatGPT; 2) Codex cloud, a cloud agent connected to your repositories; 3) IDE extension for editors like VS Code; 4) Codex CLI, the open-source terminal version (github.com/openai/codex, Apache-2.0).

## Installing Codex CLI
Source: https://developers.openai.com/codex/quickstart
Content: On macOS/Linux use the official installer, npm (npm i -g @openai/codex), or Homebrew (brew install codex). Windows support is more experimental; the docs recommend running Codex inside WSL2 for a reliable experience.

## Signing in
Source: https://developers.openai.com/codex/auth
Content: Two options: 1) Sign in with your ChatGPT account (recommended, full features including cloud tasks); 2) OpenAI API key (works for local CLI, some cloud features unavailable). Command: codex login.

## Which plans include Codex
Source: https://help.openai.com/en/articles/11369540-codex-in-chatgpt
Content: ChatGPT Plus, Pro, Business, Edu, and Enterprise plans include Codex usage, sharing limits with ChatGPT. Prices and limits change; check the official pricing page.

## What is AGENTS.md
Source: https://developers.openai.com/codex/guides/agents-md
Content: AGENTS.md is a file in your project root that tells Codex your project conventions: how to run tests, code style, and things to watch out for. Codex reads it before working in the project. In the CLI, /init generates one for you.

## Permissions and sandbox
Source: https://developers.openai.com/codex
Content: Codex uses a sandbox and approval policies to control what it can edit and run. Sandbox modes include read-only, workspace-write, and danger-full-access. Start with an approval-based mode instead of full auto.

## Useful slash commands
Source: https://developers.openai.com/codex/cli/reference
Content: /init creates an AGENTS.md; /model picks the model and reasoning effort; /permissions shows and adjusts permissions, sandbox, and writable roots.

## Configuration
Source: https://developers.openai.com/codex/config-reference
Content: Codex settings live in config.toml: model, approval policy, sandbox mode, and more. Config is layered: user-level and project-level, with project settings overriding user settings.

## Data and privacy
Source: https://developers.openai.com/codex
Content: The CLI runs on your computer, but the model runs at OpenAI, so prompts and code it reads are sent to OpenAI's servers. Business plans do not train on business data by default. Check the official data policy before using it on sensitive code.
