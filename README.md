\# CloudSentinel — AWS Cloud Incident Detection \& Safe Recovery Platform



CloudSentinel is an AWS cloud reliability engineering project designed to detect infrastructure incidents, analyze potential root causes, recommend recovery actions, and enforce human approval before any remediation can be considered.



The platform focuses on \*\*incident visibility, automated analysis, recovery recommendations, and safe human-controlled operations\*\*.



\## Key Features



\- \*\*Incident Detection:\*\* Accepts infrastructure incident events through API Gateway and EventBridge.

\- \*\*Queue-Based Processing:\*\* Uses Amazon SQS to decouple incident ingestion from processing.

\- \*\*Incident Analysis:\*\* Evaluates incident characteristics and identifies potential causes.

\- \*\*Root Cause Analysis:\*\* Examines infrastructure dependencies and incident context.

\- \*\*Risk Assessment:\*\* Evaluates incident severity and potential recovery risk.

\- \*\*Recovery Recommendations:\*\* Generates suggested actions based on incident analysis.

\- \*\*Human Approval Workflow:\*\* Creates approval requests for remediation recommendations.

\- \*\*Safety Controls:\*\* Keeps automated execution disabled. Approval does not trigger AWS remediation.

\- \*\*Incident Persistence:\*\* Stores incident records in Amazon DynamoDB.

\- \*\*Evidence Storage:\*\* Uses Amazon S3 for incident evidence.

\- \*\*Notifications:\*\* Uses Amazon SNS for incident alerts.



\## Architecture



```text

Incident Sources

&#x20;      |

&#x20;      v

Amazon API Gateway / EventBridge

&#x20;      |

&#x20;      v

Amazon SQS

&#x20;      |

&#x20;      v

AWS Lambda Incident Processor

&#x20;      |

&#x20;      +----------------------+

&#x20;      |                      |

&#x20;      v                      v

Incident Analysis       Root Cause Analysis

&#x20;      |                      |

&#x20;      +----------+-----------+

&#x20;                 |

&#x20;                 v

&#x20;         Risk Assessment

&#x20;                 |

&#x20;                 v

&#x20;      Recovery Recommendations

&#x20;                 |

&#x20;                 v

&#x20;       Human Approval Workflow

&#x20;                 |

&#x20;                 v

&#x20;      DynamoDB Approval Records



Lambda Processor

&#x20;      |

&#x20;      +----> DynamoDB Incident Records

&#x20;      |

&#x20;      +----> S3 Evidence Storage

&#x20;      |

&#x20;      +----> SNS Notifications

```



\## Technology Stack



| Category | Technologies |

|---|---|

| Cloud Platform | AWS |

| Compute | AWS Lambda |

| API | Amazon API Gateway |

| Event Processing | Amazon EventBridge |

| Messaging | Amazon SQS |

| Database | Amazon DynamoDB |

| Object Storage | Amazon S3 |

| Notifications | Amazon SNS |

| Infrastructure as Code | Terraform |

| Programming | Python |

| Testing | Pytest |

| SDK | Boto3 |



\## Project Structure



```text

CloudSentinel/

├── src/

│   ├── engine/

│   │   ├── approval\_engine.py

│   │   ├── dependency\_engine.py

│   │   ├── incident\_analyzer.py

│   │   ├── recovery\_engine.py

│   │   ├── recovery\_workflow.py

│   │   └── risk\_engine.py

│   └── lambda/

│       └── handler.py

├── tests/

├── terraform/

├── dashboard/

├── docs/

├── packages/

│   └── incident-processor.zip

├── reports/

├── simulator/

├── requirements.txt

└── README.md

```



\## Safety and Approval Design



CloudSentinel separates recovery recommendations from recovery execution.



1\. An incident is received and analyzed.

2\. The platform generates recovery recommendations.

3\. Remediation recommendations requiring approval are marked pending.

4\. A human approval decision can be recorded.

5\. AWS remediation execution remains disabled.



\*\*Important:\*\* This project does not automatically terminate, restart, modify, or delete AWS infrastructure as part of its recovery workflow.



\## Run Locally



Create and activate a Python virtual environment:



```powershell

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

```



Install dependencies:



```powershell

pip install -r requirements.txt

```



Run tests:



```powershell

python -m pytest tests -q

```



\## Test Results



The current local test suite contains \*\*80 passing tests\*\*.



```text

80 passed

```



\## Infrastructure



Terraform configuration is maintained under the `terraform/` directory.



Review the Terraform configuration and current AWS state before any deployment. Do not apply infrastructure changes without reviewing the execution plan.



\## Project Goals



\- Demonstrate AWS cloud engineering skills.

\- Apply event-driven architecture.

\- Build a modular incident analysis engine.

\- Implement human approval and safety controls.

\- Practice Infrastructure as Code.

\- Demonstrate automated testing and cloud reliability concepts.



\## Author



\*\*Darshan S. Y\*\*



GitHub: https://github.com/darshansy1234



Project: CloudSentinel — AWS Cloud Reliability Engineering



