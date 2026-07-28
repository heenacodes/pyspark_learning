FROM amazon/aws-glue-libs:5

USER root

# Install JupyterLab (not included in Glue 5.0)
RUN pip3 install jupyterlab

# Install opencode CLI
RUN curl -fsSL https://opencode.ai/install | bash && \
    OPENCODE_PATH=$(find / -name opencode -type f 2>/dev/null | head -1) && \
    ln -sf "$OPENCODE_PATH" /usr/local/bin/opencode && \
    ls -la /usr/local/bin/opencode

# Create startup script (opencode web + Jupyter)
RUN printf '#!/bin/bash\n\
/usr/local/bin/opencode web --port 4096 --hostname 0.0.0.0 > /tmp/opencode_startup.log 2>&1 &\n\
OPENCODE_PID=$!\n\
echo "Started opencode web (PID: $OPENCODE_PID) at http://localhost:4096" > /tmp/opencode_startup.log\n\
\n\
exec jupyter lab --no-browser --ip=0.0.0.0 --ServerApp.allow_root=true --ServerApp.root_dir=/home/hadoop/workspace/jupyter_workspace --ServerApp.token= --ServerApp.password=\n' \
> /home/hadoop/start.sh && chmod 755 /home/hadoop/start.sh

# Fix ownership so hadoop can write to its home directories
RUN mkdir -p /home/hadoop/.local/share/opencode/log /home/hadoop/.local/share/jupyter && \
    chown -R hadoop:hadoop /home/hadoop

# Switch back to hadoop user for security
USER hadoop
