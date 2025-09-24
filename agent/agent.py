from langchain_ollama import ChatOllama
from langchain.agents import AgentExecutor, create_react_agent
from langchain import hub
from Tools.UpdateTrainingData import get_client, get_price_history, save_price_history

# Initialize Ollama model
llm = ChatOllama(model="llama3.1:8B", base_url="http://katana:11434")

# Define tools for the agent
tools = [get_client, get_price_history, save_price_history]

# Get the ReAct prompt from LangChain Hub
prompt = hub.pull("hwchase17/react")

# Create the agent
agent = create_react_agent(llm, tools, prompt)

# Create the AgentExecutor
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

#response = agent_executor.invoke({"input": "What is the capital of France and what is 15 multiplied by 8?"})
response = agent_executor.invoke({"input": "Download price history for NVDA, display the first 10 rows of data, and save the data to a file."})
print(response["output"])