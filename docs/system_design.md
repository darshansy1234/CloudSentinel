\# CloudSentinel — System Design



\## 1. Purpose



This document describes the internal software design of CloudSentinel, including its modules, data flow, processing responsibilities, and safety boundaries.



\## 2. Design Principles



\- Modular Python architecture.

\- Event-driven incident ingestion.

\- Asynchronous processing.

\- Separation of analysis and recovery recommendation.

\- Human-controlled remediation approval.

\- Testable components.

\- Least-privilege AWS access.



\## 3. Application Modules



\### Incident Analyzer



Receives incident details and evaluates the incident type, severity, and relevant metadata.



\### Dependency Engine



Analyzes infrastructure dependency relationships to identify components that may contribute to an incident.



\### Root Cause Engine



Uses incident information and dependency context to determine potential root causes.



\### Risk Engine



Evaluates incident risk and provides information used by the recovery recommendation process.



\### Recovery Engine



Generates recovery recommendations based on incident analysis and risk information.



\### Approval Engine



Creates approval requests and validates approval decisions.



Approval states include:

\- `PENDING`

\- `APPROVED`

\- `REJECTED`

\- `NOT\_REQUIRED`



Approval never automatically enables AWS remediation.



\### Recovery Workflow



Coordinates the analysis, risk evaluation, recovery recommendation, and approval stages.



\### Lambda Handler



Acts as the application entry point for API Gateway, EventBridge, and SQS events.



It also handles persistence and notification integrations.



\## 4. Incident Data Flow



```text

Incident Event

&#x20;    |

&#x20;    v

Input Validation

&#x20;    |

&#x20;    v

Incident Analysis

&#x20;    |

&#x20;    v

Dependency Evaluation

&#x20;    |

&#x20;    v

Root Cause Analysis

&#x20;    |

&#x20;    v

Risk Evaluation

&#x20;    |

&#x20;    v

Recovery Recommendation

&#x20;    |

&#x20;    v

Approval Evaluation

&#x20;    |

&#x20;    v

Incident and Approval Persistence

&#x20;    |

&#x20;    v

Notification

```



\## 5. Data Model



\### Incident Record



Typical fields:



\- `incident\_id`

\- `incident\_type`

\- `resource\_id`

\- `resource\_type`

\- `severity`

\- `status`

\- `description`

\- `created\_at`



\### Approval Record



Typical fields:



\- `approval\_id`

\- `incident\_id`

\- `action`

\- `approval\_status`

\- `approved\_by`

\- `approved\_at`

\- `execution\_allowed`

\- `safety\_status`

\- `explanation`



\### Approval Audit Record



Designed to record approval-related history, including the associated approval identifier and audit timestamp.



The exact stored attributes should follow the implementation and Terraform schema.



\## 6. Error Handling



The application should handle:

\- Invalid incident input.

\- Unsupported incident types.

\- Missing configuration.

\- AWS service failures.

\- Invalid approval decisions.

\- Failed message processing.



Errors should be logged with enough context to support investigation without exposing secrets.



\## 7. Security Boundaries



\- AWS credentials are not stored in source code.

\- IAM permissions should follow least privilege.

\- Approval decisions must be validated.

\- Remediation execution remains disabled.

\- Public API endpoints require authentication and authorization before production use.



\## 8. Testing Strategy



Pytest validates:

\- Incident input validation.

\- Incident analysis.

\- Root cause evaluation.

\- Dependency analysis.

\- Risk evaluation.

\- Recovery recommendations.

\- Approval workflow behavior.

\- Handler integration behavior.

\- Approval persistence safeguards.



The current local suite has 80 passing tests.



\## 9. Future Improvements



\- Authenticated approval management API.

\- Idempotent SQS processing.

\- Structured logging and tracing.

\- CloudWatch operational dashboards.

\- Integration and load testing.

\- Improved failure recovery.

\- Production security review.



