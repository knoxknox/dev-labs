import asyncio
import concurrent.futures

##
# built-in: Awaitable, Coroutine
# asyncio abstractions: Future, Task
#
#      Awaitable
#     /         \
# Coroutine   Future
#                |
#               Task
#

async def fn(name):
    await asyncio.sleep(1)
    print(f"{name} after 1 sec sleep")

coroutine1 = fn("coroutine1")
coroutine2 = fn("coroutine2")

print(type(fn)) # <class 'function'>
print(type(coroutine1)) # <class 'coroutine'>
print(type(coroutine2)) # <class 'coroutine'>

print("coroutines")
asyncio.run(coroutine1) # coroutine1 after 1 sec sleep
asyncio.run(coroutine2) # coroutine2 after 1 sec sleep

##
# Run concurrently.
#
async def sleep(seconds):
    await asyncio.sleep(seconds)
    print(f"after {seconds} sec sleep")

async def run_sequential():
    await sleep(1)
    await sleep(1)
    await asyncio.create_task(sleep(1))
    await asyncio.create_task(sleep(1))

async def run_concurrent():
    task1 = asyncio.create_task(sleep(1))
    task2 = asyncio.create_task(sleep(1))
    task3 = asyncio.create_task(sleep(1))
    task4 = asyncio.create_task(sleep(1))
    await asyncio.gather(task1, task2, task3, task4)

print("concurrency")
asyncio.run(run_sequential())
asyncio.run(run_concurrent())

##
# Gather.
#
# Behaviour on exception:
# - gather: keep running other tasks in the background;
# - task group: cancels all other tasks, raises an ExceptionGroup;
#
# With return_exceptions set to true, returns exceptions as values instead.
#
async def gather_results():
    await asyncio.gather(sleep(1), sleep(3))

async def gather_results_with_exceptions():
    await asyncio.gather(sleep(1), sleep(3), return_exceptions=True)

print("gather")
asyncio.run(gather_results())
asyncio.run(gather_results_with_exceptions())

##
# Task and TaskGroup.
#
async def tasks():
    await asyncio.create_task(sleep(1))
    await asyncio.create_task(sleep(3))

async def task_group():
    async with asyncio.TaskGroup() as group:
        group.create_task(sleep(1))
        group.create_task(sleep(3))

print("tasks")
asyncio.run(tasks())
asyncio.run(task_group())

##
# Future.
#
async def futures():
    loop = asyncio.get_running_loop()

    future1 = loop.create_future()
    future2 = loop.create_future()

    loop.call_later(0.5, future1.set_result, "done")
    loop.call_later(0.5, future2.set_exception, Exception("error"))

    await asyncio.gather(future1, future2, return_exceptions=True)
    print(f"future1 done={future1.done()} result={future1.result()}")
    print(f"future2 done={future2.done()} result={future2.exception()}")

print("futures")
asyncio.run(futures())

##
# IO / CPU bound operations.
#
def io_bound():
    with open("/dev/urandom", "rb") as file:
        return file.read(100) # can block the event loop

def cpu_bound():
    return sum(i * i for i in range(10 ** 7)) # can block the event loop

async def execute():
    loop = asyncio.get_running_loop()

    # IO bound operations should run in thread pool
    with concurrent.futures.ThreadPoolExecutor() as pool:
        result = await loop.run_in_executor(pool, io_bound)
        print("Result of io bound task from thread pool executor", result)

    # CPU bound operations should run in process pool
    with concurrent.futures.ProcessPoolExecutor() as pool:
        result = await loop.run_in_executor(pool, cpu_bound)
        print("Result of cpu bound task from process pool executor", result)

print("io/cpu")
asyncio.run(execute())
