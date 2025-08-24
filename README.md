# AI-Powered SQL Generation System

An intelligent SQL generation system built with CrewAI that converts natural language queries into validated SQL statements. This multi-agent system uses a sophisticated workflow to understand user intent, validate queries, generate SQL, and ensure correctness through automated review.

## 🚀 Features

- **Natural Language Processing**: Convert plain English queries into SQL
- **Multi-Agent Architecture**: Specialized agents for different aspects of SQL generation
- **Query Validation**: Multiple validation layers to ensure SQL correctness
- **Schema Intelligence**: Automatic schema lookup and validation using Bedrock Knowledge Base
- **Iterative Refinement**: Automatic retry and improvement mechanism
- **Token Usage Tracking**: Monitor AI model usage for cost optimization
- **MCP Integration**: Model Context Protocol for enhanced AI tool capabilities

## 🏗️ Architecture

The system uses a multi-stage flow with specialized CrewAI agents:

### 1. Query Guard Crew
- **Purpose**: Initial validation of user queries
- **Function**: Checks if the query is appropriate and processable
- **Output**: Pass/fail status with reasoning

### 2. SQL Generation Crew
- **Purpose**: Core SQL generation logic
- **Agents**:
  - **NLP Parser Bot**: Interprets natural language and extracts intent
  - **Schema Lookup Bot**: Validates and enhances table/column selections
  - **Join Resolution Bot**: Determines necessary table joins
  - **SQL Generator Bot**: Creates the final SQL query
- **Output**: Generated SQL query

### 3. Review Crew
- **Purpose**: Validates generated SQL for correctness
- **Function**: Reviews SQL syntax, logic, and adherence to requirements
- **Output**: Approval or feedback for improvement

## 📁 Project Structure

```
crewai_sql_generation/
├── src/sql_generation/
│   ├── main.py                    # Main flow orchestration
│   ├── crews/                     # Agent crews
│   │   ├── query_guard_crew/      # Initial query validation
│   │   ├── sql_generation_crew/   # Core SQL generation
│   │   └── review_crew/           # SQL validation and review
│   └── tools/                     # Custom tools and utilities
├── _results/                      # Generated outputs and logs
│   ├── generated_sql.txt          # Final SQL output
│   └── *.json                     # Step-by-step results
├── knowledge/                     # Knowledge base files
├── pyproject.toml                 # Project configuration
└── README.md                      # This file
```

## 🛠️ Installation

### Prerequisites
- Python >=3.11, <3.13
- UV package manager (recommended) or pip

### Setup

1. **Install UV** (if not already installed):
   ```bash
   pip install uv
   ```

2. **Clone and navigate to the project**:
   ```bash
   cd crewai_sql_generation
   ```

3. **Install dependencies**:
   ```bash
   # Using UV (recommended)
   uv sync
   
   # Or using CrewAI CLI
   crewai install
   
   # Or using pip
   pip install -e .
   ```

4. **Configure environment variables**:
   Create a `.env` file with your API keys:
   ```bash
   MODEL=bedrock-llm-model
   AWS_REGION=aws-region-here
   ```

## 🚀 Usage

### Basic Usage

```python
from sql_generation.main import SqlGenerationFlow

# Create and run the flow
user_query = "Generate a report of all active subscriptions with external references"
flow = SqlGenerationFlow(user_input=user_query)
flow.kickoff()
```

### Command Line Usage

```bash
# Run with default example query
python -m sql_generation.main

# Or use the kickoff script
crewai flow kickoff 
```

### Custom Query Example

```python
from sql_generation.main import kickoff

# Custom query
user_input = "Show me all users who signed up last month with premium subscriptions"
kickoff(user_input=user_input)
```

## 📊 Output

The system generates several outputs:

1. **Final SQL Query**: Saved to `_results/generated_sql.txt`
2. **Step-by-step Results**: JSON files in `_results/` showing each agent's work
3. **Token Usage**: Input and output token consumption for cost tracking
4. **Validation Feedback**: Detailed reasoning from each validation step

### Example Output

```sql
SELECT operator_id, main_user_uuid, extref, license_type, 
       license_valid_from, license_valid_until, licenses_allowed_current, 
       licenses_in_use, product_variant, state, sub_last_seen_ts 
FROM total_subscriptions_table
WHERE extref IS NOT NULL 
  AND ((license_type = 'continuous' AND state = 'valid') 
       OR (license_type = 'predefined' AND license_valid_until >= CURRENT_TIMESTAMP AND state = 'valid'))
```

## 🔧 Configuration

### Agent Configuration
- **Agents**: Configured in `src/sql_generation/crews/*/config/agents.yaml`
- **Tasks**: Defined in `src/sql_generation/crews/*/config/tasks.yaml`

### MCP Server Integration
The system integrates with an MCP (Model Context Protocol) server for enhanced capabilities:

```python
# MCP configuration in main.py
PYTHON_EXECUTABLE = r"path\to\python.exe"
MCP_SERVER_SCRIPT = r"path\to\mcp_server.py"
```

## 🔄 Flow Workflow

1. **Initial Query Check**: Validate input query appropriateness
2. **SQL Generation**: Multi-agent collaborative SQL creation
3. **Review & Validation**: Automated quality assurance
4. **Retry Logic**: Up to 3 attempts for improvement if validation fails
5. **Result Saving**: Store final SQL and metadata

## 📈 Monitoring & Analytics

The system tracks:
- **Token Usage**: Input and output tokens for cost monitoring
- **Success Rates**: Query success/failure statistics
- **Retry Patterns**: Understanding common failure points
- **Agent Performance**: Individual agent effectiveness

## 🛡️ Error Handling

- **Graceful Failures**: System continues with partial results
- **Retry Mechanism**: Automatic improvement attempts
- **Detailed Logging**: Comprehensive error tracking
- **Fallback Options**: Manual intervention capabilities

## 🆘 Support

For support and questions:
- Check the `_results/` directory for detailed execution logs
- Review agent configurations in the `crews/` directories
- Examine the flow state for debugging information

## 🔮 Future Enhancements

- [ ] Support for more complex query types
- [ ] Integration with additional database schemas
- [ ] Real-time query optimization suggestions
- [ ] Web interface for easier interaction
- [ ] Performance benchmarking tools
