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

After installing the package and its example dependencies in your test
environment, run:

.. code-block:: bash

   newb check-readme .

The command checks the first fenced Python or shell example in a temporary
project copy with a fresh home directory. It skips standalone installation
lines and uses the packages already installed for the current interpreter.
It requires no account or API key. Run it only on READMEs you trust, since
the example runs with your local permissions.

It prints a single PASS or FAIL line and exits with status 0 or 1,
respectively. When the runtime reports a missing file, module or command,
the failure line includes its name. Use a Markdown path to check another
document, or set ``--timeout`` to adjust the 30 second limit.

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
