import asyncio
from datetime import datetime


def delayed_task(loop):
    print(datetime.now())
    loop.call_later(3, delayed_task, loop)

async def main():
    loop = asyncio.get_running_loop()

    loop.call_soon(delayed_task, loop)
    loop.call_soon(delayed_task, loop)
    loop.call_soon(delayed_task, loop)
    await asyncio.sleep(5) # awaits 5 sec to stop

asyncio.run(main())
