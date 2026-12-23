"""Forward port 8443 to the application, for runContainer.sh --offline.

The application's network has no way out, and a port cannot be published from it.
This runs in a second container that is on that network and on one that can
publish. It connects to one fixed address and reads nothing from what it carries.

Usage: python relay.py <application host>
"""
import asyncio
import sys

PORT = 8443


async def copy(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    finally:
        writer.close()


async def main(host):
    async def serve(reader, writer):
        try:
            upstream_reader, upstream_writer = await asyncio.open_connection(host, PORT)
        except OSError:
            writer.close()
            return
        await asyncio.gather(copy(reader, upstream_writer), copy(upstream_reader, writer),
                             return_exceptions=True)

    server = await asyncio.start_server(serve, '0.0.0.0', PORT)
    async with server:
        await server.serve_forever()


if __name__ == '__main__':
    asyncio.run(main(sys.argv[1]))
