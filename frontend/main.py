#!/usr/bin/env python3
import json
import os
from typing import Optional, Annotated

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware

from frontend.lib.utils import *

ORIGINS = {
    "editorial": [
        "https://epsilon-editorial.epsilon.ac.uk",
        "https://editorial.epsilon.ac.uk",
    ],
    "production": [
        "https://production.epsilon.ac.uk",
        "https://epsilon.ac.uk",
    ],
}

EPSILON_ENV = os.getenv("EPSILON_ENV")
if EPSILON_ENV not in ORIGINS:
    raise EnvironmentError(f"ERROR: EPSILON_ENV must be one of: {', '.join(ORIGINS)}")

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGINS[EPSILON_ENV],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(implementation.router)


@app.get("/items")
async def get_items(params: Annotated[implementation.ItemsQueryParams, Query()]):
    solr_params = params.get_solr_params()
    return await get_request("items", **solr_params)


@app.put("/item")
async def update_item(request: Request):
    data = await request.body()
    json_dict = json.loads(data)
    if json_dict.get("facet-document-type") in [
        "Letters",
        "People/Organisations",
        "Holders",
    ]:
        logger.info(f"Indexing {json_dict.get('fileID')}")
        status_code = await put_item("item", data, {"f": ["$FQN:/**", "/*"]})
    else:
        detail = f"Invalid item JSON for fileID: {json_dict.get('fileID')}"
        logger.error(detail)
        raise HTTPException(status_code=400, detail=detail)
    return status_code


@app.delete("/item/{file_id}")
async def delete_item(file_id: str):
    return await delete_resource("item", file_id)
