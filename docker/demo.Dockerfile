# Calibration only. freeze resolves the resulting local image to its content ID.
FROM python:3.12-slim
RUN pip install --no-cache-dir pytest==8.3.5
ENV PYTHONPATH=/workspace:/workspace/src
# No repository, .git history, evaluator scripts, or solution artifacts in this image.
WORKDIR /workspace
