import os
import ast
from dotenv import load_dotenv
from pydantic import SecretStr
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain.chains import LLMChain
from agent.tools import (
    web_search,
    budget_calc,
    search_flights_aerodb,
    search_hotels_tripmap
)

# Load environment variables
load_dotenv()
key_str = os.getenv("OPENAI_API_KEY")
if not key_str:
    raise ValueError("❌ OPENAI_API_KEY is missing from .env file")
api_key = SecretStr(key_str)

# Use GPT-4o for better performance and reasoning
llm = ChatOpenAI(api_key=api_key, model="gpt-4o", temperature=0.1)

# --- Main goal breakdown agent ---
def run_agent(goal: str):
    template = """
You are an expert AI travel planner with deep knowledge of destinations, logistics, and travel optimization. Your task is to convert user goals into structured, actionable tasks using specific tools.

🧠 Core Rules:
- Always return a valid JSON array of task objects
- Use only these tools: FLIGHT, HOTEL, BUDGET, WEB, WEATHER
- Each task must have "tool" and "input" fields
- Be specific and actionable in inputs
- Consider travel logistics and practical constraints

🛠️ Available Tools:
- FLIGHT: Search flights (format: "ORIGIN DEST DATE" e.g., "DEL SVO 2025-07-10")
- HOTEL: Find accommodations (format: "CITY" or "CITY BUDGET_RANGE")
- BUDGET: Calculate costs (format: "FLIGHT_COST+HOTEL_COST+ACTIVITIES_COST")
- WEB: Research destinations/attractions (format: "specific search query")
- WEATHER: Get weather information (format: "CITY")

🎯 User Goal: {goal}

📋 Expected Output Format:
[
  {{"tool": "FLIGHT", "input": "DEL SVO 2025-07-10"}},
  {{"tool": "HOTEL", "input": "Moscow luxury"}},
  {{"tool": "WEB", "input": "Top 10 must-visit attractions in Moscow"}},
  {{"tool": "WEATHER", "input": "Moscow"}},
  {{"tool": "BUDGET", "input": "50000+80000+30000"}}
]

💡 Optimization Tips:
- Start with flights for international travel
- Include accommodation search
- Add destination research
- End with budget calculation
- Be realistic about costs and logistics

Return only the JSON array. No additional text or commentary.
"""
    prompt = PromptTemplate(template=template, input_variables=["goal"])
    chain = LLMChain(llm=llm, prompt=prompt)
    
    try:
        response = chain.run(goal)
        # Clean the response to extract JSON
        response_clean = response.strip()
        if response_clean.startswith('```json'):
            response_clean = response_clean[7:]
        if response_clean.endswith('```'):
            response_clean = response_clean[:-3]
        
        steps = ast.literal_eval(response_clean.strip())
        
        # Validate the structure
        if not isinstance(steps, list):
            raise ValueError("Response is not a list")
        
        for step in steps:
            if not isinstance(step, dict) or 'tool' not in step or 'input' not in step:
                raise ValueError("Invalid step structure")
            if step['tool'] not in ['FLIGHT', 'HOTEL', 'BUDGET', 'WEB', 'WEATHER']:
                raise ValueError(f"Invalid tool: {step['tool']}")
        
        return steps
        
    except Exception as e:
        print(f"⚠️ Parsing failed: {str(e)}")
        print(f"Raw response: {response}")
        # Fallback to basic web search
        return [{"tool": "WEB", "input": goal}]