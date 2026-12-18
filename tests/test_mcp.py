import asyncio
import json
import sys

import pytest

mcp = pytest.importorskip("mcp")


def test_mcp_server_over_stdio():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    async def run():
        params = StdioServerParameters(command=sys.executable, args=["-m", "conf2journal", "mcp"])
        async with stdio_client(params) as (r, w):
            async with ClientSession(r, w) as s:
                await s.initialize()
                tools = {t.name for t in (await s.list_tools()).tools}
                assert {"list_targets", "get_style_guide", "lint_manuscript", "check_manuscript", "get_review_rubric", "list_features"} <= tools
                prompts = {p.name for p in (await s.list_prompts()).prompts}
                assert {"rewrite_to_journal", "draft_manuscript"} <= prompts
                res = await s.call_tool("lint_manuscript", {"text": "Crucially, we leverage a novel catalyst."})
                data = json.loads(res.content[0].text)
                assert {f["rule"] for f in data["findings"]} >= {"emphatic-opener", "leverage", "novel"}
                res = await s.call_tool("get_style_guide", {"field": "energy", "mode": "draft"})
                assert "Task: draft" in res.content[0].text
                res = await s.call_tool("check_manuscript", {"text": "The yield was 95% [3].",
                                                             "source": "Crucially, the yield was 92% [3]."})
                data = json.loads(res.content[0].text)
                assert {f["rule"] for f in data["findings"]} >= {"number-missing", "number-added"}

    asyncio.run(asyncio.wait_for(run(), 60))
