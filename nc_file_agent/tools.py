import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import numpy as np
import xarray as xr
from langchain_core.tools import BaseTool, tool

from nc_file_agent.constants import ENV_VAR_DATA_PATH


def get_tools() -> List[BaseTool]:
    return [list_available_files, read_file]


@tool(parse_docstring=True)
def list_available_files():
    """Use this tool to get the list of all '.nc' files that are available to you."""
    data_path = Path(os.environ.get(ENV_VAR_DATA_PATH, "data"))
    file_list = [str(fpath) for fpath in data_path.glob("*.nc")]
    return json.dumps(file_list, indent=2)


@tool(parse_docstring=True)
def read_file(file_path: str, limit: Optional[int] = None):
    """Use this tool to read a '.nc' file and return its content as json records.

    Args:
          file_path (str):  path to the nc file
          limit (int, optional): if provided number of rows to display
    """
    ds = xr.open_dataset(file_path)
    df = ds.to_dataframe()
    if limit:
        df = df.head(n=limit)
    df = df.reset_index()
    for col in df.columns:
        series_element = df[col].dropna()
        if len(series_element) > 0:
            one_element = series_element.iloc[0]
            if isinstance(one_element, datetime):
                df[col] = df[col].apply(lambda x: x.isoformat())
            elif not isinstance(
                one_element,
                (
                    str,
                    int,
                    float,
                    np.int16,
                    np.int32,
                    np.int64,
                    np.float64,
                    np.float32,
                    np.float16,
                ),
            ):
                df[col] = df[col].astype(str)
    return json.dumps(df.to_dict("records"), indent=2)
