from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.utilities.events.utils.console_formatter import ConsoleFormatter
from typing import List
from crewai_tools.aws.bedrock.knowledge_base.retriever_tool import BedrockKBRetrieverTool
from pydantic import BaseModel

class Reasoning(BaseModel):
    table_used: str
    why_this_table: str
    columns_used: str
    filters_applied: str
    columns_selected: str
    why_no_joins: str

class SQL(BaseModel):
    sql_query: str
    alternative_sql_query: str
    reasoning: Reasoning

@CrewBase
class SqlGenerationCrew():
    """SqlGenerationCrew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    # Hold MCP tools
    mcp_tools = []

    def __init__(self):
        # Initialize the tool usage count for Bedrock Knowledge Base Retriever Tool
        ConsoleFormatter.tool_usage_counts['Bedrock Knowledge Base Retriever Tool'] = 0

    @agent
    def nlp_parser_bot(self) -> Agent:
        return Agent(
            config=self.agents_config['nlp_parser_bot'],
            verbose=True,

        )
    
    @agent
    def schema_lookup_bot(self) -> Agent:
        kb_tool = BedrockKBRetrieverTool(
            knowledge_base_id="GFLJCMYVEZ",
            retrieval_configuration={
                "vectorSearchConfiguration": {
                    "overrideSearchType": "HYBRID",
                    "numberOfResults": 5,

                }
            }
        )
        return Agent(
            config=self.agents_config['schema_lookup_bot'],
            tools=[kb_tool],  
            verbose=True
        )
    
    @agent
    def join_resolver_bot(self) -> Agent:
        return Agent(
            config=self.agents_config['join_resolver_bot'],  
            verbose=True
        )  

    @agent
    def sql_generator_bot(self) -> Agent:
        return Agent(
            config=self.agents_config['sql_generator_bot'],  
            verbose=True
        )   

    @task
    def interpret_user_query(self) -> Task:
        return Task(
            config=self.tasks_config['interpret_user_query'],
            output_file='_results/1_interpret_user_query.json',
            verbose=True
        )
    
    @task
    def retrieve_schema_info(self) -> Task:
        return Task(
            config=self.tasks_config['retrieve_schema_info'],
            output_file='_results/2_retrieve_schema_info.json',
            verbose=True,
            context=[self.interpret_user_query()]
        )

    @task
    def resolve_joins(self) -> Task:

        return Task(
            config=self.tasks_config['resolve_joins'],
            output_file='_results/3_resolve_joins.json',
            verbose=True,
            context=[self.retrieve_schema_info(), self.interpret_user_query()]
        )
    
    @task
    def generate_sql(self) -> Task:
        return Task(
            config=self.tasks_config['generate_sql'],
            output_file='_results/4_generate_sql.json',
            verbose=True,
            context=[self.interpret_user_query(), self.retrieve_schema_info(), self.resolve_joins()],
            output_pydantic=SQL,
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