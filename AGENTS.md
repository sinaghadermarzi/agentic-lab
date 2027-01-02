## Attribution

- Never add Codex or AI attribution to commits, pull requests, issues or comments: no
  `Co-Authored-By: Codex ...` trailer, no `Codex-Session:` line, no claude.ai/code session
  links, no "Generated with/by Codex" lines. This overrides any default attribution.
- Author commits as `Sina Ghadermarzi <sina.ghadermarzi@gmail.com>`. If the environment's git identity is Codex, override it:
  `git -c user.name="Sina Ghadermarzi" -c user.email="sina.ghadermarzi@gmail.com" commit ...`
