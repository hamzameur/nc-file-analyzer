# nc_file_agent

## Overview

Simple `langgraph` based agent to analyze and ask questions about your `.nc` files. 

The app comes with a `streamlit` UI to facilitate interactions with the agent.

**N.B:**

The sample data is copied from [this repo](https://github.com/Unidata/netcdf4-python/tree/master/examples/data).

## Quick-start

1. Make sure the `.env` file is created based on the provided `.example.env` sample file and updated with the right variables. 
2. Run the following command :

```sh
docker-compose up --build
```

Visit http://localhost:8001 to play with the agent.

## Dev

### Prerequisites

This project uses [uv](https://docs.astral.sh/uv/#installation) to manage the python project. Make sure you have it installed

### Installing the virtual environment

Simply run :

```sh
uv sync
```

If you want ti use frozen dependencies, run :

```sh
uv sync --frozen
```
