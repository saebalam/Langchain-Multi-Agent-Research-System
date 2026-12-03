from src.tools.tools import web_search, scrape_url
from src.pipeline.pipeline import run_research_pipeline

topic = " Impact of AI in 2266 on job market"
result = run_research_pipeline(topic)
print(result)