from typing import Optional
from crewai.flow.flow import Flow, listen, router, start
from pydantic import BaseModel
from mcp import StdioServerParameters
from mcpadapt.core import MCPAdapt
from mcpadapt.crewai_adapter import CrewAIAdapter

from sql_generation.crews.query_guard_crew.query_guard_crew import (
    QueryGuardCrew,
)
from sql_generation.crews.sql_generation_crew.sql_generation_crew import (
    SqlGenerationCrew,
)
from sql_generation.crews.review_crew.review_crew import (
    ReviewCrew,
)

# === Configuration ===
import os
from pathlib import Path

# Get the project root directory (crewai_sql_generation)
PROJECT_ROOT = Path(__file__).parent.parent.parent
PYTHON_EXECUTABLE = PROJECT_ROOT / "src" / "sql_generation" / "mcp" / "report_schema_mcp_server" / ".venv" / "Scripts" / "python.exe"
MCP_SERVER_SCRIPT = PROJECT_ROOT / "src" / "sql_generation" / "mcp" / "report_schema_mcp_server" / "mcp_server.py"

def get_mcp_tools():
    """Helper to construct MCP tool adapter."""
    return MCPAdapt(
        StdioServerParameters(
            command=str(PYTHON_EXECUTABLE),
            args=[str(MCP_SERVER_SCRIPT)]
        ),
        CrewAIAdapter(),
    )

class SqlGenerationFlowState(BaseModel):
    user_input: str = ""
    generated_sql: str = ""
    feedback: Optional[str] = None
    input_token_usage: Optional[int] = 0
    output_token_usage: Optional[int] = 0
    status: str = ""
    retry_count: int = 0

class SqlGenerationFlow(Flow[SqlGenerationFlowState]):
    """
    Flow to handle the SQL generation process.
    """

    def __init__(self, user_input: str):
        super().__init__()
        self.state.user_input = user_input
        
    @start()
    def initial_query_check(self):
        """
        Run the initial query guard checks.
        """
        print("Running initial query guard checks...")
        inputs = {'user_input': self.state.user_input}
        try:
            result = QueryGuardCrew().crew().kickoff(inputs=inputs)

            self.state.status = result["status"]
            self.state.feedback = result["reasoning"]
            self.state.input_token_usage += int(result.token_usage.prompt_tokens)
            self.state.output_token_usage += int(result.token_usage.completion_tokens)

            if self.state.status == "fail":
                return "fail"
            elif self.state.status == "success":
                return "generate_sql"  
            else:
                print(f"Unknown status: {self.state.status}")
                return "fail"
        except Exception as e:
            self.state.status = "fail"
            self.state.feedback = str(e)
            print(f"❌ Error occurred: {str(e)}.")
            return "fail"

    @listen("initial_query_check")
    def generate_sql(self):
        """
        Start the SQL generation process.
        """
        print("Generating SQL...")

        if self.state.status == "fail":
            return "fail"

        inputs = {'user_input': self.state.user_input}

        try:
            with get_mcp_tools() as tools:
                sql_generation_crew = SqlGenerationCrew()
                sql_generation_crew.mcp_tools = tools
                result = (
                    sql_generation_crew.crew().kickoff(inputs=inputs)
                )
                print("Raw result from crew:", result)
                self.state.user_input = self.state.user_input
                self.state.generated_sql = result["sql_query"]
                self.state.input_token_usage += int(result.token_usage.prompt_tokens)
                self.state.output_token_usage += int(result.token_usage.completion_tokens)
        except Exception as e:
            self.state.status = "fail"
            self.state.feedback = str(e)    
            print(f"❌ Error occurred: {str(e)}.")

    @router(generate_sql)
    def route(self):
        if self.state.status == "fail":
            return "fail"

        if self.state.retry_count > 3:
            return "max_retry_exceeded"

        inputs={
            "generated_sql": self.state.generated_sql, 
            "user_input": self.state.user_input
            }

        result = ReviewCrew().crew().kickoff(inputs=inputs)
        self.state.status = result["status"]
        self.state.feedback = result["feedback"]
        self.state.retry_count += 1
        self.state.input_token_usage += int(result.token_usage.prompt_tokens)
        self.state.output_token_usage += int(result.token_usage.completion_tokens)
        if self.state.status == "ok":
            return "complete"

        return "generate_sql"
    
    @listen("complete")
    def save_result(self):
        print("Generated SQL is valid")
        print("Generated SQL:", self.state.generated_sql)
        print("input_token_usage:", self.state.input_token_usage)
        print("output_token_usage:", self.state.output_token_usage)

        # Save the valid Generated SQL to a file
        with open("_results/generated_sql.txt", "w") as file:
            file.write(self.state.generated_sql)
    
    @listen("max_retry_exceeded")
    def max_retry_exceeded_exit(self):
        print("Max retry count exceeded")
        print("Generated SQL:", self.state.generated_sql)
        print("Feedback:", self.state.feedback)
        print("input_token_usage:", self.state.input_token_usage)
        print("output_token_usage:", self.state.output_token_usage)

    @listen("fail")
    def generation_fail(self):
        print("SQL generation failed")
        print("Generated SQL:", self.state.generated_sql)
        print("Feedback:", self.state.feedback)
        print("input_token_usage:", self.state.input_token_usage)
        print("output_token_usage:", self.state.output_token_usage)


def kickoff(user_input: str = ""):

    user_input = "Generate a report that includes all activated “Total” subscriptions, ensuring that the external reference field is mandatory"
    sql_generation_flow = SqlGenerationFlow(user_input=user_input)
    sql_generation_flow.kickoff()
    #return sql_generation_flow

def plot():
    sql_generation_flow = SqlGenerationFlow()
    sql_generation_flow.plot()

if __name__ == "__main__":
    kickoff()