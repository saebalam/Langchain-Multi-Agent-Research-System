
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from src.tools.tools import web_search,scrape_url
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


load_dotenv

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite", # or "gemini-3.1-pro-preview"
    temperature=0
)

def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search]
    )

def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url]
    )

#writer chain
writer_prompt = ChatPromptTemplate.from_messages([
    ("system","You are an expert research writer. Write clear, structured and insightful reports"),
    ("human","""write a detailed research report on the topic below.
    
Topic: {topic}
Research Gathered: {research}
Structure the report as:
- Introduction
- Key findings
- Conclusion
- Sources(list all urls found in the research

Be detailed, factual and professional.
    """)
])

writer_chain = writer_prompt | llm | StrOutputParser()


#critic chain
critic_prompt = ChatPromptTemplate.from_messages([
    ("system","You are a sharp and constructive research critic. Be honst and specific."),
    ("human","""Review the research report below and evaluate it correctly.
Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
...
""")
])

critic_chain = critic_prompt | llm | StrOutputParser()