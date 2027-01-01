# Installation

## Requirements

- Python **3.10+** (tested on Python 3.14)
- `pip` and `venv`

## Create a Project Environment

Create a project folder and activate a virtual environment:

```bash
mkdir my-cloudberry-app
cd my-cloudberry-app
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

## Install CloudBerry

```bash
pip install cloudberry
```

This installs `cloudberry` along with its runtime dependency (`Flask`).

## Verify Installation

```bash
python -c "import cloudberry; print(cloudberry.__version__)"
```

Expected output:

```text
1.0.0
```
