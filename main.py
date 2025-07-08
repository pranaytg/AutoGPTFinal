import streamlit as st
import asyncio
from agent.planner_chain import run_agent
from agent.tasks import execute_task, execute_task_async
from agent.summarizer_chain import summarize_results
from agent.pdf_gen import generate_pdf
import plotly.express as px

st.set_page_config(page_title="AutoGPT-for-You", layout="wide")
st.title("🤖 AutoGPT-for-You — Smarter Personal Agent")
st.markdown("""
<style>
    .main {background-color: #f9f9f9;}
    h1 {color: #2c3e50;}
    .stButton>button {background-color: #2ecc71; color: white; font-weight: bold;}
</style>
""", unsafe_allow_html=True)

goal = st.text_input("🌟 Enter your goal")

if st.button("🚀 Run Agent") and goal:
    with st.spinner("🤖 Thinking, planning, and executing..."):
        try:
            tasks = run_agent(goal)  # 🔧 run_agent now expects a string only

            col1, col2 = st.columns([1, 2])

            with col1:
                st.subheader("📋 Planned Tasks")
                for i, t in enumerate(tasks, 1):
                    st.markdown(f"**{i}.** `{t['tool']}` → `{t['input']}`")

            with col2:
                st.subheader("🛁 Execution Results")
                results = []
                costs = []
                
                # Create progress bar
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for idx, task in enumerate(tasks):
                    status_text.text(f"Executing task {idx + 1}/{len(tasks)}: {task['tool']}")
                    
                    try:
                        # Execute task (handles both sync and async)
                        result = execute_task(task)
                        result_summary = result["summary"]
                        result_type = result.get("type", "generic")
                        
                        icon = {
                            "flight": "✈️",
                            "hotel": "🏨",
                            "budget": "💰",
                            "web": "🌐",
                            "weather": "🌤️"
                        }.get(result_type, "📌")
                        
                        with st.expander(f"{icon} {task['tool']} → {task['input']}"):
                            st.markdown(result_summary)
                            if result_type == "budget":
                                try:
                                    # Extract numbers from budget summary
                                    import re
                                    numbers = re.findall(r'\d+', result_summary)
                                    if numbers:
                                        amount = int(numbers[-1])  # Take the last number as total
                                        costs.append((task['tool'], amount))
                                except:
                                    pass
                        
                        results.append({"task": task, "result": result_summary})
                        
                    except Exception as e:
                        error_msg = f"❌ Task failed: {str(e)}"
                        st.error(error_msg)
                        results.append({"task": task, "result": error_msg})
                    
                    # Update progress
                    progress_bar.progress((idx + 1) / len(tasks))
                
                status_text.text("✅ All tasks completed!")
                progress_bar.empty()

                if costs:
                    total = sum(x[1] for x in costs)
                    st.success(f"💵 Estimated Total Budget: ₹{total:,}")
                    chart = px.bar(x=[x[0] for x in costs], y=[x[1] for x in costs],
                                   labels={"x": "Task", "y": "Cost (₹)"},
                                   title="Cost Breakdown by Task",
                                   color_discrete_sequence=["#3498db"])
                    st.plotly_chart(chart, use_container_width=True)

            st.subheader("🧠 Final GPT-Curated Summary")
            try:
                summary = summarize_results(results)
                st.markdown(summary, unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Summary generation failed: {str(e)}")
                # Fallback summary
                st.markdown("### Summary\nUnable to generate AI summary. Please review the individual task results above.")

            st.success("✅ All tasks completed.")
            
            try:
                pdf_path = generate_pdf(results, summary if 'summary' in locals() else "Summary unavailable")
                with open(pdf_path, "rb") as f:
                    st.download_button("📄 Download PDF Report", f, "travel_plan.pdf")
            except Exception as e:
                st.error(f"PDF generation failed: {str(e)}")
                
        except Exception as e:
            st.error(f"❌ Agent execution failed: {str(e)}")
            st.info("Please check your input and try again.")
