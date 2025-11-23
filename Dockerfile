FROM ghcr.io/astral-sh/uv:0.7.13-python3.12-bookworm as builder

WORKDIR /nc_file_agent
COPY pyproject.toml uv.lock ./
RUN uv export --frozen --no-editable --no-emit-project --no-dev --no-hashes --format requirements-txt > requirements.txt

FROM python:3.12.1-slim as final
WORKDIR /nc_file_agent
COPY --from=builder /nc_file_agent/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
RUN rm -f requirements.txt
COPY nc_file_agent/ nc_file_agent/
COPY pyproject.toml ./
RUN pip install .
ENV LANGGRAPH_APP_PORT=8001
EXPOSE $LANGGRAPH_APP_PORT
CMD sh -c "streamlit run nc_file_agent/streamlit.py --server.address 0.0.0.0 --server.port ${LANGGRAPH_APP_PORT}"
