# Workflow

The environment variable `DEPS_IMAGE` contains the Docker image with all dependencies pre-installed.
**All project code and tests MUST run inside this container:**

```bash
docker run --rm -v "$(pwd):/repo" -w /repo "$DEPS_IMAGE" python3 -m pytest tests/test_wrappers.py::test_response_set_status[588-588-588 Unknown] tests/test_wrappers.py::test_response_set_status[999-999-999 Unknown] tests/test_wrappers.py::test_response_set_status_code[588-588 Unknown] tests/test_wrappers.py::test_response_set_status_code[999-999 Unknown] -xvs
```

Do NOT `pip install` on the host — the container already has everything.
Make sure all tests passed after making changes.
