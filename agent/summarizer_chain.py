import os
import json
from dotenv import load_dotenv
from pydantic import SecretStr
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain.chains import LLMChain

load_dotenv()
key_str = os.getenv("OPENAI_API_KEY")
if not key_str:
    raise ValueError("❌ OPENAI_API_KEY is missing from .env file")

api_key = SecretStr(key_str)

# Use GPT-4o for better summarization
llm = ChatOpenAI(api_key=api_key, model="gpt-4o", temperature=0.3)

summary_prompt = PromptTemplate(
    input_variables=["results"],
    template="""
You are an expert travel planner and analyst. Your task is to create a comprehensive, well-organized travel report from the raw tool outputs provided.

📋 Instructions:
- Group results by category (Flights, Hotels, Budget, Research, Weather)
- Extract key information and insights
- Provide actionable recommendations
- Format the output in a professional, easy-to-read manner
- Use emojis and formatting to make it visually appealing
- Highlight any important warnings or limitations

🔍 Raw Results:
{results}

📊 Please create a comprehensive travel report with the following structure:

## 🎯 Trip Overview
[Brief summary of the trip plan]

## ✈️ Flight Information
[Flight details and recommendations]

## 🏨 Accommodation
[Hotel information and suggestions]

## 💰 Budget Analysis
[Cost breakdown and financial insights]

## 🌍 Destination Research
[Key attractions and activities]

## 🌤️ Weather Information
[Weather data and recommendations]

## 📝 Recommendations
[Actionable next steps and tips]

## ⚠️ Important Notes
[Any warnings, limitations, or considerations]

Make the report informative, actionable, and visually appealing.
""",
    template_format="f-string"
)

summarizer_chain = LLMChain(llm=llm, prompt=summary_prompt)

def summarize_results(results: list[dict]) -> str:
    try:
        # Format results for better processing
        formatted_results = []
        for r in results:
            task_info = f"**{r['task'].get('tool', 'Unknown')}**: {r['task'].get('input', 'No input')}"
            result_info = f"Result: {r['result']}"
            formatted_results.append(f"{task_info}\n{result_info}")
        
        text = "\n\n---\n\n".join(formatted_results)
        
        # Generate summary
        summary = summarizer_chain.run({"results": text})
        
        # Clean up the response
        summary = summary.strip()
        if summary.startswith('```markdown'):
            summary = summary[11:]
        if summary.endswith('```'):
            summary = summary[:-3]
        
        return summary
        
    except Exception as e:
        print(f"Summarization failed: {e}")
        # Fallback summary
        return f"""
## 🎯 Trip Summary

Unable to generate AI summary due to an error: {str(e)}

### Raw Results:
{chr(10).join([f"- {r['task'].get('tool', 'Unknown')}: {r['result'][:100]}..." for r in results])}

Please review the individual task results for detailed information.
"""
