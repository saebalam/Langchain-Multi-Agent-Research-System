from typing import Callable, Optional

from src.agents.agents import build_search_agent, build_reader_agent, writer_chain, critic_chain


def run_research_pipeline(topic: str, progress_callback: Optional[Callable[[str, str], None]] = None) -> dict:
    state={}

    def report_progress(stage: str, status: str) -> None:
        if progress_callback:
            progress_callback(stage, status)


    print("\n" + "="*50)
    print("Step 1 - Search agent is working...")
    print("="*50)

    report_progress("Search agent", "running")

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages": [("user",f"Find recent, reliable and detaied information about: {topic}")]
    })

    state["search_results"] = search_result['messages'][-1].content
    print("\n search result ", state['search_results'])
    report_progress("Search agent", "complete")


    print("\n" + "="*50)
    print("Step 2 - Reader agent is working...")
    print("="*50)

    report_progress("Reader agent", "running")
    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages": [("user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search_results'][:800]}"
        )]
    })

    state['scraped_content'] = reader_result['messages'][-1].content
    print("\nscraped content: \n", state['scraped_content'])
    report_progress("Reader agent", "complete")


    print("\n" + "="*50)
    print("Step 3 - Writing agent is working...")
    print("="*50)

    report_progress("Writing agent", "running")

    research_combined = (
        f"SEARCH RESULTS : \n {state['search_results']} \n\n"
        f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']} \n\n"
    )

    state["report"] = writer_chain.invoke({
        "topic": topic,
        "research": research_combined
    })

    print("\n Final Report \n",state['report'])
    report_progress("Writing agent", "complete")


    #critic

    print("\n" + "="*50)
    print("Step 4 - Critic is working...")
    print("="*50)

    report_progress("Critic agent", "running")
    state["feedback"] = critic_chain.invoke({
        "report": state['report'],
    })

    print("\n Critic Report \n",state['feedback'])
    report_progress("Critic agent", "complete")

    return state
