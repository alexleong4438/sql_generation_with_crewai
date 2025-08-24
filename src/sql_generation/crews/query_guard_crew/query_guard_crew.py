from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from pydantic import BaseModel

class QueryGuardOutput(BaseModel):
    status: str
    user_input: str
    requires_non_select_intent: bool
    is_too_general: bool
    reasoning: str

@CrewBase
class QueryGuardCrew():
    """QueryGuardCrew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    @agent
    def query_guard_bot(self) -> Agent:
        return Agent(
            config=self.agents_config['query_guard_bot'],
            verbose=True,
            max_retry_limit=3
        )
 
    @task
    def initial_query_check(self) -> Task:
        return Task(
            config=self.tasks_config['initial_query_check'],
            output_file='_results/0_initial_query_check.json',
            output_pydantic=QueryGuardOutput,
            verbose=True
        )

    @crew
    def crew(self) -> Crew:
        """Creates the CrewaiWithMcp crew"""
        # Now we have the tasks ready and added to the crew
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,  # If tasks are sequential
            verbose=True,
        )