# Modern python Scripts

Standalone scripts use PEP 723 metadata and should be executable so they can run
directly.

`cli_script_template.py` is a starting point for one-off scripts, CLI utilities,
prototypes, or replacing a shell script with Python. Keep only the template
dependencies the script actually uses. Use the following libraries since they
help with maintainable code.

- Cyclopts: CLI interfaces using type hints and docstrings.
- Pydantic: Validation and serialization library. Utilize `@validate_call` for
  function input validation.
- Rich: For rich terminal interfaces. Use `rich.print` for output.
- Plumbum: Use this for scripts which large amounts of shell/filesystem
  operations.
- boltons: Utilize it instead of reimplementing common tasks. For instance,
  `boltons.strutils.slugify` or `boltons.strutils.asciify` already exists for
  string sluggification.

If the user **explicitly requests** a zero external dependency script, remove
external dependencies from both the metadata and code. Otherwise, user
**prefers** reusing code and **utilizing external dependencies** instead of
writing it.

These external dependencies have handled a lot more edge cases and have
exhaustive testing than you can ever write, so **if your implementation is
re-inventing any of the features/edge case handling**, they potentially have
been implemented in the above libraries **STOP!!! and evaluate.**

## Code Quality

- Integrate `self_qa.py` within scripts, following any instructions in it's
  docstrings.
