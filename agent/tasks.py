import asyncio
from agent.tools import (
    web_search,
    budget_calc,
    search_flights_aerodb,
    search_hotels_tripmap,
    get_weather_info
)
import time

MAX_RETRIES = 2


def safe_run(tool_func, input_str):
    """Synchronous wrapper for tool functions"""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return tool_func(input_str)
        except Exception as e:
            if attempt == MAX_RETRIES:
                return f"⚠️ Tool failed after {MAX_RETRIES} attempts. Error: {str(e)}"
            time.sleep(1)


async def safe_run_async(tool_func, input_str):
    """Asynchronous wrapper for async tool functions"""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return await tool_func(input_str)
        except Exception as e:
            if attempt == MAX_RETRIES:
                return f"⚠️ Tool failed after {MAX_RETRIES} attempts. Error: {str(e)}"
            await asyncio.sleep(1)


async def execute_task_async(task: dict) -> dict:
    """Async version of execute_task for async tools"""
    tool = task.get("tool", "UNKNOWN").strip().upper()
    input_str = task.get("input", "")

    if tool == "WEB":
        return {"summary": safe_run(web_search, input_str), "type": "web"}
    elif tool == "BUDGET":
        return {"summary": safe_run(budget_calc, input_str), "type": "budget"}
    elif tool == "FLIGHT":
        return {"summary": await safe_run_async(search_flights_aerodb, input_str), "type": "flight"}
    elif tool == "HOTEL":
        return {"summary": await safe_run_async(search_hotels_tripmap, input_str), "type": "hotel"}
    elif tool == "WEATHER":
        return {"summary": await safe_run_async(get_weather_info, input_str), "type": "weather"}
    else:
        return {"summary": f"❌ Task not recognized or unsupported: {task}", "type": "generic"}


def execute_task(task: dict) -> dict:
    """Synchronous wrapper for execute_task_async"""
    tool = task.get("tool", "UNKNOWN").strip().upper()
    input_str = task.get("input", "")

    if tool == "WEB":
        return {"summary": safe_run(web_search, input_str), "type": "web"}
    elif tool == "BUDGET":
        return {"summary": safe_run(budget_calc, input_str), "type": "budget"}
    elif tool == "FLIGHT":
        # Run async function in sync context
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If we're already in an async context, create a new loop
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, safe_run_async(search_flights_aerodb, input_str))
                    result = future.result(timeout=60)
                return {"summary": result, "type": "flight"}
            else:
                result = loop.run_until_complete(safe_run_async(search_flights_aerodb, input_str))
                return {"summary": result, "type": "flight"}
        except Exception as e:
            return {"summary": f"⚠️ Flight search failed: {str(e)}", "type": "flight"}
    elif tool == "HOTEL":
        # Run async function in sync context
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If we're already in an async context, create a new loop
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, safe_run_async(search_hotels_tripmap, input_str))
                    result = future.result(timeout=60)
                return {"summary": result, "type": "hotel"}
            else:
                result = loop.run_until_complete(safe_run_async(search_hotels_tripmap, input_str))
                return {"summary": result, "type": "hotel"}
        except Exception as e:
            return {"summary": f"⚠️ Hotel search failed: {str(e)}", "type": "hotel"}
    elif tool == "WEATHER":
        # Run async function in sync context
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If we're already in an async context, create a new loop
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, safe_run_async(get_weather_info, input_str))
                    result = future.result(timeout=60)
                return {"summary": result, "type": "weather"}
            else:
                result = loop.run_until_complete(safe_run_async(get_weather_info, input_str))
                return {"summary": result, "type": "weather"}
        except Exception as e:
            return {"summary": f"⚠️ Weather lookup failed: {str(e)}", "type": "weather"}
    else:
        return {"summary": f"❌ Task not recognized or unsupported: {task}", "type": "generic"}