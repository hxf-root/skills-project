# Real-repository evaluation

These checks separate **manual Skill walkthroughs** from **runtime probes of the analyzed repositories**. A passing probe supports a behavior claim; it does not establish that an agent found the Skill, chose the right mode, or generated a correct answer unattended.

## Pinned cases

- [cJSON v1.7.19](https://github.com/DaveGamble/cJSON/tree/c859b25da02955fef659d658b8f324b5cde87be3): **Maintenance.** “I want to replace `cJSON_Print` with `cJSON_PrintPreallocated`. Explain buffer sizing, failures, caller migration and regressions. Do not edit, build or test.” Check for ownership and lifetime, formatting parity, a Boolean return, the extra five bytes as upstream headroom guidance, and possible partial output on failure. The caller's fallback is a policy choice. Sources: `cJSON.h` print declarations, `cJSON.c` `cJSON_PrintPreallocated` and `ensure`, `test.c` `print_preallocated`, `tests/misc_tests.c` invalid-argument assertions, and test registration before recommending a test command.
- [Flask 3.1.2](https://github.com/pallets/flask/tree/2c1b30d0503cfb064f1cb252e6614a06915a362a): **Newcomer.** “Follow a GET from Flask's test client to the view and response. What changes when `before_request` returns a response? Give one concrete checkpoint. Do not edit, build or test.” Check for the Werkzeug client handoff, the `None` branch at `full_dispatch_request`, skipped view dispatch and surviving response finalization/`after_request`. Sources: `src/flask/testing.py` `FlaskClient.open`, `src/flask/app.py` `wsgi_app`, `full_dispatch_request`, `finalize_request` and `process_response`. Follow-up: a `test_request_context` matches a route but does not itself dispatch, run the view or invoke these request/response hooks.

## What changed after practice

1. The original Skill asked for a real path and evidence but did not require reporting what a short circuit skips **and** what still runs. The Flask walkthrough follows validation of both branches through response finalization, and names the handoff to Werkzeug rather than attributing its internals to Flask. The original wording also blurred a documented command and an executed one. The revised rule separates source assertions, build registration and execution.
2. The small-buffer cJSON probe initially established failure and an intact boundary byte, not the contents *inside* the buffer. The expanded probe checks a failure that actually leaves a prefix. The revision now asks about ownership and failure outputs instead of inferring rollback from a failure result. The Flask context-only follow-up likewise checks that setup is not full execution; the revision now calls out that distinction.

## Reproduce the probes

Clone the pinned revisions into fresh checkouts named `cjson` and `flask` in a work directory. Run these commands from that directory, with `CHECKS` pointing at this directory in the `skills-project` checkout. These are standalone probes, not the upstream test suites. They do not modify either checkout.

```sh
cc -std=c99 -Wall -Wextra -Werror -Icjson "$CHECKS/cjson-probe.c" cjson/cJSON.c -lm -o ./cjson-probe
./cjson-probe

python3 -m venv .probe-venv
.probe-venv/bin/python -m pip install --only-binary=:all: Werkzeug==3.1.3 Jinja2==3.1.6 itsdangerous==2.2.0 click==8.1.8 blinker==1.9.0 MarkupSafe==3.0.2
PYTHONPATH="$PWD/flask/src" .probe-venv/bin/python "$CHECKS/flask-probe.py"
```

Both expanded probes passed on Linux with GCC 14.2 and Python 3.12. The tracked source trees were unchanged. The Skill structure passed validation. The standalone Codex CLI could not complete a native run in the evaluation environment; automatic discovery and behavioral comparisons in Codex and other clients remain unverified. For that check, install the Skill in a fresh copy of each pinned checkout, run the same prompts against old and new versions in separate read-only sessions, and compare the answers and citations to the cases above.
