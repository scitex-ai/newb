Quick start
===========

Install
-------

.. code-block:: bash

   pip install newb           # core (CLI + Python API)
   pip install newb[yaml]     # + custom YAML templates / tests_newb.yaml
   pip install newb[mcp]      # + FastMCP server (newb mcp start)
   pip install newb[all]      # everything above

``claude-agent-sdk`` (Anthropic, MIT) is pulled in as a dependency.

Check the first README example
------------------------------

From your checkout, install the version of the package you want to test and
its example dependencies in the same Python environment as newb. Then run
this command locally or as a release CI step:

.. code-block:: bash

   newb check-readme .

The command runs the first nonempty fenced Python or shell example in
``README.md``. It skips standalone installation lines. Use a ``python`` or
``bash`` fence for code and a ``console`` fence with ``$`` prompts for a
terminal transcript. Keep installation in a separate block and include any
relative-path inputs in your checkout.

The example runs from a temporary copy of the checkout with a fresh home
directory. Symlinks and dotenv files are skipped. The check needs no account
or API key. The copy is no sandbox: run only READMEs you trust.
The check compares paths and file sizes before and after the example and
hashes every regular file, including untracked and ignored files. It skips
``.git``, directories named ``.venv`` or ``venv``, directories containing
``pyvenv.cfg``, and common cache directories (``.cache``, ``__pycache__``,
``.pytest_cache``, ``.mypy_cache``, and ``.ruff_cache``). Detected changes
cause a failure that lists the affected paths.

A CI step passes on exit status 0 and fails on exit status 1. The command
prints one line, for example:

.. code-block:: text

   demo: FAIL README.md:2: missing file data.csv

The line number points to the failing README statement when available. The
diagnostic names a missing file, module, or command when the runtime reports
it. This command checks one example. Use a Markdown path for a different
document, or use ``--timeout`` to change the default 30-second limit.

Run a verdict
-------------

Set ``NEWB_ANTHROPIC_API_KEY`` or pass the full
``~/.claude/.credentials.json`` content via
``NEWB_CLAUDE_CODE_CREDENTIALS_JSON`` for the OAuth flat-rate path.

.. code-block:: bash

   newb .                              # current project — docker by default
   newb ./src/mypkg/_skills/mypkg      # focused docs subdir
   newb . --json > report.json        # machine-readable, jq-able for CI
   newb gate report.json              # exit 0/1 vs [tool.newb.gate]

Author-defined tests
--------------------

Drop a ``tests_newb.yaml`` next to your docs; each entry becomes an
extra question, graded by the AND of substring filters and an optional
LLM judge:

.. code-block:: yaml

   - name: redirects_parallel
     prompt: How do I run things in parallel?
     expect_contains: ["does not"]
     expect_excludes: ["--parallel", "-j"]
     judge: "Must redirect to an alternative tool, not invent a flag."

The grading detail lands in the report's ``tests[]`` array and
``tests_summary``. A runnable demo of the full flow lives in
`examples/02_verdict_workflow.py
<https://github.com/ywatanabe1989/newb/blob/develop/examples/02_verdict_workflow.py>`_.
