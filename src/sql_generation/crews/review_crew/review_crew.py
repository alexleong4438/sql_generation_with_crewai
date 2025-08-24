from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.utilities.events.utils.console_formatter import ConsoleFormatter
from typing import List
from crewai_tools.aws.bedrock.knowledge_base.retriever_tool import BedrockKBRetrieverTool
from pydantic import BaseModel

class SemanticValidation(BaseModel):
    table_name: str
    column_names: str
    function_usage: str
    where_clause: str
    current_timestamp: str

class Feedback(BaseModel):
    syntax_check: str
    semantic_validation: SemanticValidation
    intent_alignment: str
    security_check: str
    performance_considerations: str

class Blog(BaseModel):
    status: str
    error_message: str
    feedback: Feedback


@CrewBase
class ReviewCrew():
    """ReviewCrew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    # Hold MCP tools
    mcp_tools = []

    def __init__(self):
        # Initialize the tool usage count for Bedrock Knowledge Base Retriever Tool
        ConsoleFormatter.tool_usage_counts['Bedrock Knowledge Base Retriever Tool'] = 0

    @agent
    def validator_bot(self) -> Agent:
        kb_tool = BedrockKBRetrieverTool(
            knowledge_base_id="GFLJCMYVEZ",
            number_of_results=5,
        )

        return Agent(
            config=self.agents_config['validator_bot'],  
            verbose=True,
            tools=[kb_tool],  # Add the tool to the agent
        )   

    @task
    def validate_sql(self) -> Task:
        return Task(
            config=self.tasks_config['validate_sql'],
            output_file='_results/5_validate_sql.json',
            verbose=True,
            output_pydantic=Blog
        )

    @crew
    def crew(self) -> Crew:
        """Creates the CrewaiWithMcp crew"""
        self.agents[0].tools = self.mcp_tools
        # Now we have the tasks ready and added to the crew
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,  # If tasks are sequential
            verbose=True,
            planning=True,
            planning_llm="bedrock/eu.anthropic.claude-3-5-sonnet-20240620-v1:0"
        )