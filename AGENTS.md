# Spark + Iceberg + Glue Development with OpenCode

## Project Structure
- `Dockerfile` - Builds on amazon/aws-glue-libs:5 with JupyterLab and opencode
- `docker-compose.yml` - Runs Jupyter + Spark + opencode web UI
- `jupyter_workspace/` - Mounted as Jupyter workspace for notebooks

## OpenCode Access
- **Web UI**: http://localhost:4096 (opencode web)
- **Jupyter Lab**: http://localhost:8888
- **Terminal**: Run `opencode` in Jupyter terminal for TUI mode
- **Server API**: http://localhost:4096 (OpenAPI at /doc)

## Using OpenCode in Jupyter
1. Open Jupyter Lab at http://localhost:8888
2. Open a terminal in Jupyter and run `opencode` for the TUI
3. Or open http://localhost:4096 for the opencode web UI
4. Or use `!opencode <prompt>` in a notebook cell

## Environment
- AWS Glue 5.0 with Spark
- Apache Iceberg (pre-loaded)
- Python 3.x
- opencode CLI installed globally
