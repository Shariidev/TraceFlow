# TraceFlow – AI-Powered Workflow Orchestration & Observability

**TraceFlow** is an AI-powered workflow orchestration and observability platform that transforms natural-language task descriptions into structured, executable workflows. It combines Google Gemini for workflow planning and failure diagnosis, Prefect for workflow orchestration, and Streamlit for an interactive execution-monitoring interface.

The platform helps users create workflows, review execution plans, monitor individual steps, inspect execution history, and understand workflow failures.

---

## Project Overview

As workflows become more complex, manually defining execution steps, managing dependencies, and identifying failures can become difficult.

TraceFlow addresses this challenge by introducing AI-assisted workflow planning and centralized execution observability. Users can describe a task in natural language, receive a structured workflow plan, review it before execution, and monitor the workflow through an interactive dashboard.

## Problem Statement

Workflow automation systems can be difficult to configure and monitor. Users need visibility into individual execution steps, dependencies, outputs, and failures. TraceFlow aims to simplify workflow creation and improve execution transparency through AI-assisted planning, orchestration, and traceability.

## Solution Summary

TraceFlow uses Google's Gemini API to convert natural-language task descriptions into structured workflow plans using a predefined registry of available tools.

The generated plan can be reviewed before execution. Prefect manages the execution of workflow steps and their dependencies. TraceFlow provides execution monitoring, trace history, and AI-assisted failure analysis through its Streamlit interface.

When a workflow fails, Gemini helps analyse the available failure information and provides diagnostic explanations and recovery recommendations.

---

## Tech Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Frontend / User Interface | Streamlit |
| AI Model / API | Google Gemini API – Gemini 3.5 Flash Lite |
| Workflow Orchestration | Prefect 3.9.5 |
| Data Processing | Pandas |
| Data Visualization | Plotly |
| Data Validation | Pydantic |
| Database | SQLite |
| Environment Configuration | python-dotenv |
| Testing Framework | pytest |
| Version Control | Git and GitHub |
| Deployment Target | Streamlit Community Cloud |

---

## Features Implemented

- **AI-Powered Workflow Planning:** Converts natural-language task descriptions into structured workflows using Google Gemini.
- **Pre-Execution Plan Review:** Allows users to inspect workflow steps, registered tools, inputs, and dependencies before approving execution.
- **Workflow Orchestration:** Uses Prefect to execute workflow tasks and manage step dependencies.
- **Step-Level Execution Monitoring:** Displays individual workflow step statuses and execution information.
- **Execution Traceability:** Maintains execution records for inspecting workflow activity and history.
- **AI-Assisted Failure Diagnosis:** Uses Gemini to analyse workflow failures and generate explanations and recovery recommendations.
- **Failure and Dependency Handling:** Makes failed steps and dependent skipped steps visible during execution.
- **Interactive Dashboard:** Provides a cyberpunk-inspired interface for workflow planning, execution, and monitoring.
- **Execution History:** Allows users to inspect previously recorded workflow executions.

---

## Technical Architecture

TraceFlow follows a modular architecture that separates workflow planning, execution, registered tools, tracing, persistence, recovery, and the user interface.

### Workflow Execution Flow

```text
           USER TASK
               |
               v
         STREAMLIT UI
               |
               v
         GEMINI PLANNER
               |
               v
      STRUCTURED WORKFLOW PLAN
               |
               v
        PLAN REVIEW / APPROVAL
               |
               v
        PREFECT ORCHESTRATOR
               |
               v
        REGISTERED TOOL EXECUTION
               |
         +-----+------+
         |            |
         v            v
    SUCCESSFUL      FAILURE
    EXECUTION       DETECTION
         |            |
         v            v
    TRACE AND      GEMINI FAILURE
    HISTORY        DIAGNOSIS
         |            |
         v            v
    EXECUTION      RECOMMENDATIONS
    DASHBOARD
```

### Main Components

- **Planner:** Generates structured workflow plans from natural-language instructions using Gemini.
- **Workflow Models:** Defines the structure of workflow plans and individual workflow steps.
- **Prefect Runner:** Orchestrates workflow execution.
- **Tools:** Contains the predefined operations available to generated workflows.
- **Tracing:** Supports execution tracking and trace history.
- **Database:** Supports persistence of application execution information.
- **Recovery:** Provides failure diagnosis and recovery recommendations.
- **Streamlit Interface:** Provides workflow creation, plan review, execution monitoring, and trace inspection.

---

## Project Structure

```text
TraceFlow/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── core/
├── data/
├── database/
├── models/
├── recovery/
├── tests/
├── tools/
├── tracing/
└── ui/
```

Each module is organized around a specific responsibility, helping keep the application modular and maintainable.

---

## Setup and Run Instructions

### Prerequisites

- Python 3.12 or compatible Python version.
- Git.
- Google Gemini API key.

### 1. Clone the repository

```bash
git clone https://github.com/Shariidev/TraceFlow.git
cd TraceFlow
```

### 2. Create a virtual environment

**Windows:**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Ensure that `prefect==3.9.5` is included in `requirements.txt`, as Prefect is required by the workflow execution engine.

### 4. Configure the Gemini API key

Create a `.env` file in the project root directory:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
```

Get an API key from:

https://aistudio.google.com/apikey

**Important:** Never commit your `.env` file or expose your API key in a public repository.

### 5. Run the application

```bash
streamlit run app.py
```

Open the local application in your browser:

```text
http://localhost:8501
```

---

## Deployment

**Deployment Status:** Not deployed yet.

**Hosting Target:** Streamlit Community Cloud.

The application is designed to run locally using the setup instructions above. A public deployment URL will be added here if deployment is completed.

For cloud execution, configure the Gemini API key in Streamlit Community Cloud under the application's Secrets settings:

```toml
GEMINI_API_KEY = "your_actual_gemini_api_key"
```

---

## Demo Video

**YouTube Demonstration:**  
https://youtu.be/GaM8gwruMwo

The demonstration showcases the TraceFlow interface and its main workflow, including:

- Command Center and application navigation.
- Natural-language workflow creation.
- AI-generated workflow planning and plan review.
- Workflow execution using Prefect.
- Failure handling and AI-assisted diagnosis.
- Successful workflow execution.
- Step-level execution details and trace history.

---

## Example Workflow

TraceFlow demonstrates workflow automation using a customer feedback processing dataset.

The example workflow consists of four registered operations:

1. **Load Dataset:** Loads the customer feedback records.
2. **Validate Data:** Validates the loaded feedback records.
3. **Categorize Feedback:** Categorizes feedback into relevant categories.
4. **Calculate Statistics:** Calculates summary statistics from the processed records.

This example demonstrates how a natural-language task can be converted into a sequence of executable operations with dependencies.

---

## Testing and Validation

The application has been manually tested using successful and failure-based workflow scenarios.

### Successful Execution Scenario

The customer feedback workflow was executed to verify:

- Dataset loading.
- Data validation.
- Feedback categorization.
- Statistical calculations.
- Step-level execution status tracking.
- Execution details and trace history.

### Failure Execution Scenario

A failure scenario was demonstrated to examine:

- Failed workflow step visibility.
- Handling of dependent steps.
- Execution status tracking.
- Gemini-assisted failure diagnosis.
- Recovery recommendations.

These scenarios demonstrate the application's workflow orchestration, monitoring, and diagnostic capabilities. They do not imply that every possible workflow or failure condition has been tested.

---

## Known Limitations

- **Predefined Tool Registry:** Workflows can execute only using the tools registered within the application. Gemini does not independently create arbitrary executable tools.
- **API Dependency:** AI-powered planning and failure diagnosis require a valid Gemini API key and an available Google API service.
- **Plan Validation:** AI-generated workflow plans should be reviewed and approved before execution.
- **Recovery Capabilities:** The current implementation provides AI-assisted failure diagnosis and recovery recommendations. It should not be considered a fully autonomous self-healing platform.
- **Dataset Scope:** The demonstrated feedback-processing workflow uses the supplied sample dataset. Other tasks require appropriate registered tools and compatible inputs.
- **Execution Environment:** Successful execution depends on the required Python dependencies, environment configuration, and available system resources.

---

## References and AI Tools Used

### AI Model and API

- [Google Gemini API Documentation](https://ai.google.dev/gemini-api/docs)
- [Google AI Studio](https://aistudio.google.com/)

### Frameworks and Libraries

- [Streamlit](https://docs.streamlit.io/)
- [Prefect](https://docs.prefect.io/)
- [Pandas](https://pandas.pydata.org/docs/)
- [Plotly](https://plotly.com/python/)
- [Pydantic](https://docs.pydantic.dev/)
- [Python](https://docs.python.org/3/)
- [SQLite](https://www.sqlite.org/docs.html)
- [python-dotenv](https://github.com/theskumar/python-dotenv)
- [pytest](https://docs.pytest.org/)

### Dataset

- `data/customer_feedback.csv` – Sample customer feedback dataset used to demonstrate the data-processing workflow.

---

## Acknowledgements

This project was developed as an individual hackathon submission for CloudCosmos Technologies LLP.

Special acknowledgement to Google Gemini and the developers and maintainers of the open-source frameworks and libraries used in this project.

---

## Project Links

- **GitHub Repository:** https://github.com/Shariidev/TraceFlow
- **YouTube Demo:** https://youtu.be/GaM8gwruMwo
- **Live Application:** Not deployed yet.

---

*TraceFlow – Making AI-powered workflow execution observable, traceable, and understandable.*
