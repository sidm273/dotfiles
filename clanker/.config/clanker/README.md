# Notes

Why go through all the hassle of symlinking instructions and skills? Aren't
there tools for it?

- I used this scheme long before a consistent standard existed and it still
  isn't supported coherently by some tools. _If it ain't broke.._
- Hopefully, all this madness converges into something sane and XDG compliant.
- Issues to follow: <https://github.com/agentskills/agentskills/issues/513>

## TODO

### fish-scripting

- Add custom preferred fish patterns.

### New skills

- Add a minimal POSIX sh scripting skill.

### dotfiles-helper

- Review and replace the codeblocks with scripts.
- Break the skill into smaller parts/index it, since it is loads setup info for
  regular usage.

### META

- Consider defining a plugin/pack whatever?
- add a meta skill which can help in improving skills but strictly based on
  session history? See if anything is already available from a reliable source.

### Skills under consideration

```sh
npx skills add https://github.com/github/awesome-copilot --skill automate-this
npx skills add https://github.com/github/awesome-copilot --skill create-tldr-page
# data analysis.
npx skills add https://github.com/k-dense-ai/scientific-agent-skills --skill exploratory-data-analysis
# see if data-viz is needed or marimo can handle it.
npx skills add https://github.com/anthropics/knowledge-work-plugins --skill data-visualization
# touch grass section.
# docs handling
npx skills add https://github.com/anthropics/skills --skill pdf
npx skills add https://github.com/anthropics/skills --skill pptx
npx skills add tristan-mcinnis/pptx-from-layouts-skill
# maybe..maybe
npx skills add https://github.com/tondevrel/scientific-agent-skills --skill xarray
npx skills add https://github.com/hafley66/claude-research --skill tree-sitter-grammars
npx skills add https://github.com/corruptmemory/claude-stuff --skill tree-sitter-grammar
```
