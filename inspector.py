import sys, asyncio, json, re
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    path = Path(__file__).with_name("figure_server.py")
    cfg = StdioServerParameters(command=sys.executable, args=[str(path)])
    async with stdio_client(cfg) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            question = sys.argv[1]
            match = re.search(r"\b(4\.[45])\b", question)
            if not match:
                raise ValueError("Укажите номер рисунка 4.4 или 4.5")
            reply = await session.call_tool("dominant_color", arguments={"figure":match[1]})
            if reply.isError:
                raise ValueError(reply.content[0].text)
            print(json.dumps(dict(question=question, result=json.loads(reply.content[0].text))))

asyncio.run(main())
